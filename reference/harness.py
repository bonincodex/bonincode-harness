"""Bonin Code Harness (BCH) reference implementation.

Zero-dependency Python (standard library only), newly written for BCH.
This is a *reference skeleton* that actually enforces the loop protocol
mechanisms (red-first, budgets, kill switch, gate immutability, denylist,
human gate, checkpoints, stall detection, evidence, lessons/RSI,
adaptive rigor, maker-checker) so each rule is executable and testable.
It is NOT a production engine: no sandboxing beyond argv-exec + env
whitelist + cwd confinement + timeout, no distributed state, no real
token/cost metering (callers report usage; demo values are simulated
and labelled as such).

Loop protocol (see ../LOOP-PROTOCOL.md):
    INIT -> RED_PROOF -> PLAN -> ACT -> VERIFY
    VERIFY pass -> GATE -> DONE
    VERIFY fail -> FAIL -> FEEDBACK -> ACT   (回环)
    stall / budget exhausted -> STALL / ESCALATE
    kill switch / gate tamper -> HALTED
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import subprocess
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable, Optional, Sequence

__all__ = [
    "State", "Budget", "CommandResult", "Claim", "Lesson", "Proposal",
    "Harness", "HarnessError", "InvalidTransition", "RedFirstError",
    "BudgetExceeded", "KillSwitchError", "GateTamperError",
    "MakerCheckerError", "ApprovalError", "EvidenceError",
    "UnsafeCommandError", "CommandTimeout",
    "compute_rigor", "normalize_output", "stall_signature",
    "scan_numeric_claims", "sanitized_env", "match_denylist",
    "file_hash",
]

# --------------------------------------------------------------------------
# States & transitions
# --------------------------------------------------------------------------

class State:
    INIT = "INIT"
    RED_PROOF = "RED_PROOF"
    PLAN = "PLAN"
    ACT = "ACT"
    VERIFY = "VERIFY"
    FAIL = "FAIL"
    FEEDBACK = "FEEDBACK"
    GATE = "GATE"
    DONE = "DONE"
    STALL = "STALL"
    ESCALATE = "ESCALATE"
    HALTED = "HALTED"


# Ordered "happy path" stages, used for checkpoint invalidation of
# downstream stages when an artifact is tampered with.
STAGE_ORDER = [State.INIT, State.RED_PROOF, State.PLAN, State.ACT,
               State.VERIFY, State.GATE, State.DONE]

ALLOWED_TRANSITIONS = {
    State.INIT: {State.RED_PROOF, State.HALTED, State.ESCALATE},
    State.RED_PROOF: {State.PLAN, State.HALTED, State.ESCALATE},
    State.PLAN: {State.ACT, State.HALTED, State.ESCALATE},
    State.ACT: {State.VERIFY, State.HALTED, State.ESCALATE},
    State.VERIFY: {State.GATE, State.FAIL, State.STALL,
                   State.HALTED, State.ESCALATE},
    State.FAIL: {State.FEEDBACK, State.ACT, State.HALTED, State.ESCALATE},
    State.FEEDBACK: {State.ACT, State.PLAN, State.HALTED, State.ESCALATE},
    State.GATE: {State.DONE, State.HALTED, State.ESCALATE},
    State.STALL: {State.ESCALATE, State.HALTED},
    # After a human resolves an escalation the loop may re-plan.
    State.ESCALATE: {State.PLAN, State.HALTED},
    State.HALTED: set(),
    State.DONE: set(),
}


# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------

class HarnessError(Exception):
    """Base class for all harness enforcement failures."""


class InvalidTransition(HarnessError):
    pass


class RedFirstError(HarnessError):
    """Verify command passed before any fix (green-start) and no override."""


class BudgetExceeded(HarnessError):
    pass


class KillSwitchError(HarnessError):
    pass


class GateTamperError(HarnessError):
    pass


class MakerCheckerError(HarnessError):
    pass


class ApprovalError(HarnessError):
    pass


class EvidenceError(HarnessError):
    pass


class UnsafeCommandError(HarnessError):
    pass


class CommandTimeout(HarnessError):
    pass


# --------------------------------------------------------------------------
# Small pure helpers (individually testable)
# --------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def file_hash(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


_ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
_TIMESTAMP_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?"
    r"|\b\d{2}:\d{2}:\d{2}(?:\.\d+)?\b")
_DURATION_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:ms|us|µs|ns|s|sec|secs|seconds|m|min|minutes)\b",
    re.IGNORECASE)
_HEXADDR_RE = re.compile(r"0x[0-9a-fA-F]+")


def normalize_output(text: str) -> str:
    """Normalize verify output for stall detection.

    Strips ANSI escapes, timestamps, durations and hex addresses, and
    collapses whitespace, so two runs that differ only in timing noise
    produce the same signature.
    """
    text = _ANSI_RE.sub("", text or "")
    text = _TIMESTAMP_RE.sub("<ts>", text)
    text = _DURATION_RE.sub("<dur>", text)
    text = _HEXADDR_RE.sub("<addr>", text)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return "\n".join(lines)


def stall_signature(text: str) -> str:
    return hashlib.sha256(normalize_output(text).encode("utf-8")).hexdigest()


_NUMERIC_RE = re.compile(r"\d+(?:\.\d+)?\s*%|\b\d+(?:\.\d+)?\b")


def scan_numeric_claims(text: str) -> list:
    """Return numeric tokens (percentages / numbers) found in *text*.

    Every such token is a numeric claim that must be bound to a source
    before the loop may finish (weak models fabricate figures).
    """
    return [m.group(0).strip() for m in _NUMERIC_RE.finditer(text or "")]


_ENV_WHITELIST = {"PATH", "HOME", "LANG", "LC_ALL", "LC_CTYPE", "TERM",
                  "TMPDIR", "TZ", "USER", "PYTHONPATH", "SYSTEMROOT"}
_SENSITIVE_RE = re.compile(r"KEY|SECRET|TOKEN|PASSWORD|CREDENTIAL|AUTH",
                           re.IGNORECASE)


def sanitized_env(base: Optional[dict] = None) -> dict:
    """Whitelisted environment for subprocesses.

    Only whitelisted names pass through, and any name matching
    *KEY*/*SECRET*/*TOKEN*/*PASSWORD*/*CREDENTIAL*/*AUTH* is stripped
    even if it were whitelisted. Credentials never reach verify/act
    commands through the environment.
    """
    base = os.environ if base is None else base
    return {k: v for k, v in base.items()
            if k in _ENV_WHITELIST and not _SENSITIVE_RE.search(k)}


def match_denylist(changed_files: Iterable[str],
                   patterns: Sequence[str]) -> list:
    """Return [(file, pattern), ...] for changed files hitting the denylist."""
    hits = []
    for f in changed_files or []:
        norm = str(f).replace(os.sep, "/")
        for pat in patterns or []:
            if (fnmatch.fnmatch(norm, pat)
                    or fnmatch.fnmatch(os.path.basename(norm), pat)
                    or fnmatch.fnmatch(norm, pat.lstrip("/"))):
                hits.append((norm, pat))
                break
    return hits


_RIGOR_TABLE = {
    # (capability, risk) -> level. Risk overrides capability:
    # high/critical risk is always L3, even for a strong model.
    ("strong", "low"): "L0", ("strong", "medium"): "L1",
    ("strong", "high"): "L3", ("strong", "critical"): "L3",
    ("medium", "low"): "L1", ("medium", "medium"): "L2",
    ("medium", "high"): "L3", ("medium", "critical"): "L3",
    ("weak", "low"): "L2", ("weak", "medium"): "L3",
    ("weak", "high"): "L3", ("weak", "critical"): "L3",
}
_FORCE_L3_TAGS = {"payments", "payment", "auth", "prod", "production",
                  "secrets", "billing", "deletion"}


def compute_rigor(model_capability: str = "medium", risk: str = "medium",
                  denylist_hit: bool = False,
                  risk_tags: Optional[Iterable[str]] = None) -> str:
    """Adaptive rigor L0-L3 from model capability x task risk.

    L0 = strong model, low risk: minimal process.
    L3 = weak model or high risk: full process + human gate.
    A denylist hit or a payments/auth/prod tag forces L3 unconditionally.
    """
    if denylist_hit:
        return "L3"
    tags = {str(t).lower() for t in (risk_tags or [])}
    if tags & _FORCE_L3_TAGS:
        return "L3"
    cap = str(model_capability).lower()
    if cap not in ("weak", "medium", "strong"):
        raise ValueError(f"unknown model_capability: {model_capability!r}")
    rsk = str(risk).lower()
    if rsk not in ("low", "medium", "high", "critical"):
        raise ValueError(f"unknown risk: {risk!r}")
    return _RIGOR_TABLE[(cap, rsk)]


# --------------------------------------------------------------------------
# Budget (four dimensions, hard-checked before and after every round)
# --------------------------------------------------------------------------

@dataclass
class Budget:
    max_iterations: int = 10
    max_duration_s: float = 3600.0
    max_tokens: int = 200_000
    max_cost_usd: float = 10.0
    # usage (tokens/cost are reported by the caller; demo values are
    # simulated and labelled simulated=True in the metering records)
    used_iterations: int = 0
    used_duration_s: float = 0.0
    used_tokens: int = 0
    used_cost_usd: float = 0.0

    def _dimensions(self):
        return [
            ("iterations", self.used_iterations, self.max_iterations),
            ("duration_s", self.used_duration_s, self.max_duration_s),
            ("tokens", self.used_tokens, self.max_tokens),
            ("cost_usd", self.used_cost_usd, self.max_cost_usd),
        ]

    def warnings(self, threshold: float = 0.8) -> list:
        """Dimensions at >=80% of their cap (early warning, not yet fatal)."""
        out = []
        for name, used, cap in self._dimensions():
            if cap and used >= threshold * cap:
                out.append(f"budget {name} at {used}/{cap} "
                           f"({used / cap:.0%} >= 80% warning)")
        return out

    def exceeded(self, strict: bool = False) -> list:
        """Dimensions over their cap (hard stop -> ESCALATE).

        Post-round checks use strict=False: reaching the cap exactly
        finishes the current round (so a loop may use its full budget
        and still verify/finish), exceeding it escalates immediately.
        Pre-round checks for a new consuming round use strict=True:
        at the cap, no new round may start.
        """
        if strict:
            return [f"budget {name} exhausted: {used}/{cap}"
                    for name, used, cap in self._dimensions()
                    if cap is not None and used >= cap]
        return [f"budget {name} exhausted: {used}/{cap}"
                for name, used, cap in self._dimensions()
                if cap is not None and used > cap]

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Budget":
        return cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})


# --------------------------------------------------------------------------
# Records
# --------------------------------------------------------------------------

@dataclass
class CommandResult:
    argv: list
    exit_code: int
    stdout: str
    stderr: str
    duration_s: float

    @property
    def ok(self) -> bool:
        return self.exit_code == 0

    @property
    def output(self) -> str:
        return (self.stdout or "") + (self.stderr or "")


@dataclass
class Claim:
    text: str
    status: str = "pending"          # supported | waived | pending
    source: Optional[str] = None
    source_verified: bool = False
    note: Optional[str] = None
    numeric_tokens: list = field(default_factory=list)

    def validate(self) -> None:
        if self.status not in ("supported", "waived", "pending"):
            raise EvidenceError(f"unknown claim status: {self.status!r}")
        if self.status == "supported":
            if not self.source:
                raise EvidenceError(
                    f"supported claim needs a source: {self.text!r}")
            if not self.source_verified:
                raise EvidenceError(
                    f"supported claim needs a *verified* source: {self.text!r}")
        if self.status == "waived" and not self.note:
            raise EvidenceError(f"waived claim needs a note: {self.text!r}")
        if self.numeric_tokens and self.status == "supported" \
                and not self.source:
            raise EvidenceError(
                f"numeric claim {self.numeric_tokens} must bind a source")


@dataclass
class Lesson:
    category: str
    summary: str
    loop_id: str = ""
    created_at: str = field(default_factory=_now_iso)


@dataclass
class Proposal:
    """RSI promotion proposal. Always starts PENDING; a human must
    approve it, and even approval here never writes a skill file --
    applying it is a separate, human-owned step."""
    category: str
    summary: str
    lesson_count: int
    status: str = "PENDING"          # PENDING | APPROVED | REJECTED
    approver: Optional[str] = None
    created_at: str = field(default_factory=_now_iso)


# --------------------------------------------------------------------------
# The harness
# --------------------------------------------------------------------------

class Harness:
    """One governed loop. See module docstring for the state machine."""

    def __init__(self, workdir, verify_cmd: Sequence[str],
                 budget: Optional[Budget] = None,
                 denylist: Optional[Sequence[str]] = None,
                 gate_files: Optional[Sequence[str]] = None,
                 global_kill_marker: Optional[str] = None,
                 approval_level: str = "A1",
                 model_capability: str = "medium", risk: str = "medium",
                 risk_tags: Optional[Iterable[str]] = None,
                 stall_threshold: int = 3,
                 command_timeout_s: float = 120.0,
                 loop_id: str = "loop-1",
                 resume: bool = False):
        self.workdir = Path(workdir).resolve()
        self.workdir.mkdir(parents=True, exist_ok=True)
        if isinstance(verify_cmd, (str, bytes)) or not verify_cmd:
            raise UnsafeCommandError(
                "verify_cmd must be a non-empty argv list, not a string")
        self.verify_cmd = [str(a) for a in verify_cmd]
        self.budget = budget or Budget()
        self.denylist = list(denylist or [])
        self.approval_level = approval_level
        self.model_capability = model_capability
        self.risk = risk
        self.risk_tags = list(risk_tags or [])
        self.rigor = compute_rigor(model_capability, risk,
                                   risk_tags=self.risk_tags)
        self.stall_threshold = max(2, int(stall_threshold))
        self.command_timeout_s = command_timeout_s
        self.loop_id = loop_id

        self.state_dir = self.workdir / ".bch"
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.checkpoint_path = self.state_dir / "state.json"
        # Kill switch: per-loop marker inside the state dir, plus an
        # optional global marker shared by every loop.
        self.local_kill_marker = self.state_dir / "PAUSE"
        self.global_kill_marker = (Path(global_kill_marker)
                                   if global_kill_marker else None)

        self.state = State.INIT
        self.history = []            # [{from,to,at,reason}]
        self.completed_stages = []   # stages finished with valid artifacts
        self.artifact_hashes = {}    # stage -> {relpath: sha256}
        self.metering = []           # per-round usage records
        self.warnings = []
        self.claims = []
        self.lessons = []
        self.proposals = []
        self.denylist_hits = []
        self.forced_human_gate = False
        self.red_proof_result = None
        self.red_override = None
        self.plan_text = None
        self.last_act_actor = None
        self.last_verify_actor = None
        self._stall_signatures = []
        self.last_resume_outcome = None
        self.gate = {"status": "PENDING", "level": approval_level,
                     "approver": None, "scope": None, "proxy": None,
                     "decided_at": None}
        self._started = time.monotonic()

        # Gate immutability: register hashes of verify/acceptance files
        # up front; any later change halts the loop.
        self.gate_hashes = {}
        for gf in gate_files or []:
            p = self._resolve_in_workdir(gf)
            if not p.is_file():
                raise HarnessError(f"gate file does not exist: {gf}")
            self.gate_hashes[str(p.relative_to(self.workdir))] = file_hash(p)

        if resume and self.checkpoint_path.is_file():
            # Do not overwrite the existing checkpoint; reload it
            # (including the originally registered gate hashes, so a
            # verify script tampered between runs is still caught).
            self.resume()
        else:
            self.checkpoint()

    # -- paths -------------------------------------------------------------
    def _resolve_in_workdir(self, path) -> Path:
        p = Path(path)
        if not p.is_absolute():
            p = self.workdir / p
        p = p.resolve()
        if self.workdir not in p.parents and p != self.workdir:
            raise UnsafeCommandError(
                f"path escapes workdir: {path!r}")
        return p

    # -- checkpointing (atomic tmp + rename) -------------------------------
    def checkpoint(self) -> Path:
        data = {
            "loop_id": self.loop_id,
            "state": self.state,
            "rigor": self.rigor,
            "approval_level": self.approval_level,
            "history": self.history,
            "completed_stages": self.completed_stages,
            "artifact_hashes": self.artifact_hashes,
            "gate_hashes": self.gate_hashes,
            "gate": self.gate,
            "budget": self.budget.to_dict(),
            "metering": self.metering,
            "warnings": self.warnings,
            "claims": [asdict(c) for c in self.claims],
            "lessons": [asdict(l) for l in self.lessons],
            "proposals": [asdict(p) for p in self.proposals],
            "denylist_hits": self.denylist_hits,
            "forced_human_gate": self.forced_human_gate,
            "red_proof_result": self.red_proof_result,
            "red_override": self.red_override,
            "plan_text": self.plan_text,
            "last_act_actor": self.last_act_actor,
            "last_verify_actor": self.last_verify_actor,
            "stall_signatures": self._stall_signatures,
            "saved_at": _now_iso(),
        }
        tmp = self.checkpoint_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                       encoding="utf-8")
        os.replace(tmp, self.checkpoint_path)   # atomic rename
        return self.checkpoint_path

    def register_artifact(self, stage: str, path) -> str:
        """Record an artifact hash for a stage (checkpoint integrity)."""
        p = self._resolve_in_workdir(path)
        if not p.is_file():
            raise HarnessError(f"artifact does not exist: {path}")
        rel = str(p.relative_to(self.workdir))
        self.artifact_hashes.setdefault(stage, {})[rel] = file_hash(p)
        if stage not in self.completed_stages:
            self.completed_stages.append(stage)
        self.checkpoint()
        return rel

    def should_skip(self, stage: str) -> bool:
        """True if *stage* completed and all its artifacts still hash-match."""
        if stage not in self.completed_stages:
            return False
        for rel, digest in self.artifact_hashes.get(stage, {}).items():
            p = self.workdir / rel
            if not p.is_file() or file_hash(p) != digest:
                return False
        return True

    def resume(self) -> dict:
        """Reload the checkpoint; invalidate tampered stages + downstream.

        Returns {"skipped": [...], "invalidated": [...]} where *skipped*
        are completed stages whose artifacts are still valid (safe to
        skip on resume) and *invalidated* lost that status because an
        artifact changed; everything downstream of the first tampered
        stage is invalidated too, and the loop state rewinds to it.
        """
        if not self.checkpoint_path.is_file():
            raise HarnessError("no checkpoint to resume from")
        data = json.loads(self.checkpoint_path.read_text(encoding="utf-8"))
        self.state = data["state"]
        self.history = data.get("history", [])
        self.completed_stages = list(data.get("completed_stages", []))
        self.artifact_hashes = data.get("artifact_hashes", {})
        if data.get("gate_hashes"):
            self.gate_hashes = data["gate_hashes"]
        self.gate = data.get("gate", self.gate)
        self.budget = Budget.from_dict(data.get("budget", {}))
        self.metering = data.get("metering", [])
        self.warnings = data.get("warnings", [])
        self.claims = [Claim(**c) for c in data.get("claims", [])]
        self.lessons = [Lesson(**l) for l in data.get("lessons", [])]
        self.proposals = [Proposal(**p) for p in data.get("proposals", [])]
        self.denylist_hits = data.get("denylist_hits", [])
        self.forced_human_gate = data.get("forced_human_gate", False)
        self.red_proof_result = data.get("red_proof_result")
        self.red_override = data.get("red_override")
        self.plan_text = data.get("plan_text")
        self.last_act_actor = data.get("last_act_actor")
        self.last_verify_actor = data.get("last_verify_actor")
        self._stall_signatures = data.get("stall_signatures", [])

        invalidated = []
        first_bad_idx = None
        for stage in list(self.completed_stages):
            if not self.should_skip(stage):
                idx = (STAGE_ORDER.index(stage)
                       if stage in STAGE_ORDER else len(STAGE_ORDER))
                if first_bad_idx is None or idx < first_bad_idx:
                    first_bad_idx = idx
        if first_bad_idx is not None:
            for stage in list(self.completed_stages):
                idx = (STAGE_ORDER.index(stage)
                       if stage in STAGE_ORDER else len(STAGE_ORDER))
                if idx >= first_bad_idx:
                    invalidated.append(stage)
                    self.completed_stages.remove(stage)
            # Rewind to the first invalidated stage (unless terminal).
            if self.state not in (State.DONE, State.HALTED):
                self.state = STAGE_ORDER[first_bad_idx]
        skipped = [s for s in self.completed_stages if self.should_skip(s)]
        self.checkpoint()
        self.last_resume_outcome = {"skipped": skipped,
                                    "invalidated": invalidated}
        return self.last_resume_outcome

    # -- state machine ------------------------------------------------------
    def transition(self, new_state: str, reason: str = "") -> None:
        if new_state == self.state:
            return
        allowed = ALLOWED_TRANSITIONS.get(self.state, set())
        # HALTED / ESCALATE are reachable from any non-terminal state.
        if self.state not in (State.DONE, State.HALTED) and \
                new_state in (State.HALTED, State.ESCALATE):
            allowed = allowed | {new_state}
        if new_state not in allowed:
            raise InvalidTransition(
                f"{self.state} -> {new_state} is not allowed")
        self.history.append({"from": self.state, "to": new_state,
                             "at": _now_iso(), "reason": reason})
        self.state = new_state
        self.checkpoint()

    def _halt(self, reason: str) -> None:
        if self.state not in (State.DONE, State.HALTED):
            self.history.append({"from": self.state, "to": State.HALTED,
                                 "at": _now_iso(), "reason": reason})
            self.state = State.HALTED
            self.checkpoint()

    def _escalate(self, reason: str) -> None:
        if self.state not in (State.DONE, State.HALTED, State.ESCALATE):
            self.history.append({"from": self.state, "to": State.ESCALATE,
                                 "at": _now_iso(), "reason": reason})
            self.state = State.ESCALATE
            self.checkpoint()

    # -- per-round guards ----------------------------------------------------
    def check_kill_switch(self) -> None:
        """Read both kill markers. Present => HALTED, every round."""
        for marker, scope in ((self.global_kill_marker, "global"),
                              (self.local_kill_marker, "per-loop")):
            if marker is not None and Path(marker).exists():
                self._halt(f"{scope} kill switch marker present: {marker}")
                raise KillSwitchError(
                    f"{scope} kill switch active ({marker}); loop HALTED")

    def check_gate_integrity(self) -> None:
        """Verify/acceptance files must hash-match their registration."""
        for rel, digest in self.gate_hashes.items():
            p = self.workdir / rel
            if not p.is_file() or file_hash(p) != digest:
                self._halt(f"gate file tampered or missing: {rel}")
                raise GateTamperError(
                    f"gate file {rel} changed since registration; "
                    f"loop HALTED")

    def check_budget(self, phase: str) -> list:
        """Hard budget check (pre- and post-round). >=80% warns;
        at/over cap escalates. Returns warning strings."""
        # Wall-clock duration counts too, not only reported usage.
        elapsed = time.monotonic() - self._started
        if elapsed > self.budget.used_duration_s:
            self.budget.used_duration_s = elapsed
        warns = self.budget.warnings()
        for w in warns:
            entry = f"[{phase}] {w}"
            if entry not in self.warnings:
                self.warnings.append(entry)
        # Only starting a new ACT round is strict: verifying/finishing
        # the final allowed iteration must remain possible at the cap.
        exceeded = self.budget.exceeded(strict=(phase == "pre-act"))
        if exceeded:
            self._escalate(f"budget exceeded ({phase}): "
                           + "; ".join(exceeded))
            raise BudgetExceeded(
                f"budget exceeded ({phase}): " + "; ".join(exceeded)
                + "; loop ESCALATED")
        return warns

    def _round_guards(self, phase: str) -> None:
        self.check_kill_switch()
        self.check_gate_integrity()
        self.check_budget(phase)

    def report_usage(self, tokens: int = 0, cost_usd: float = 0.0,
                     duration_s: float = 0.0, simulated: bool = False,
                     phase: str = "report") -> dict:
        """Meter one round. Tokens/cost are caller-reported; simulated
        values must pass simulated=True and are labelled as such."""
        self.budget.used_tokens += int(tokens)
        self.budget.used_cost_usd += float(cost_usd)
        self.budget.used_duration_s += float(duration_s)
        record = {"iteration": self.budget.used_iterations,
                  "phase": phase, "tokens": int(tokens),
                  "cost_usd": float(cost_usd),
                  "duration_s": float(duration_s),
                  "simulated": bool(simulated), "at": _now_iso()}
        self.metering.append(record)
        self.checkpoint()
        return record

    # -- safe command execution ---------------------------------------------
    def run_command(self, argv: Sequence[str], cwd=None,
                    timeout_s: Optional[float] = None) -> CommandResult:
        """Run argv with no shell, whitelisted env, cwd confined to the
        workdir, and a timeout. A string command is refused outright."""
        if isinstance(argv, (str, bytes)) or not argv:
            raise UnsafeCommandError(
                "command must be a non-empty argv list (no shell strings)")
        argv = [str(a) for a in argv]
        run_cwd = self._resolve_in_workdir(cwd) if cwd else self.workdir
        started = time.monotonic()
        try:
            proc = subprocess.run(
                argv, shell=False, cwd=str(run_cwd),
                env=sanitized_env(), capture_output=True, text=True,
                timeout=timeout_s or self.command_timeout_s)
        except subprocess.TimeoutExpired as exc:
            raise CommandTimeout(
                f"command timed out after "
                f"{timeout_s or self.command_timeout_s}s: {argv[0]}") from exc
        return CommandResult(argv=argv, exit_code=proc.returncode,
                             stdout=proc.stdout, stderr=proc.stderr,
                             duration_s=time.monotonic() - started)

    # -- loop phases ----------------------------------------------------------
    def red_proof(self, checker_actor: str, override: bool = False,
                  override_reason: str = "") -> CommandResult:
        """Red-first: the verify command must FAIL before any fix.

        A green start means the acceptance test proves nothing, so it is
        refused -- unless explicitly overridden, which is recorded.
        """
        if self.state != State.INIT:
            raise InvalidTransition(
                f"red_proof requires INIT, currently {self.state}")
        self._round_guards("pre-red-proof")
        self.transition(State.RED_PROOF, "running verify before any fix")
        result = self.run_command(self.verify_cmd)
        self.red_proof_result = {
            "exit_code": result.exit_code, "checker": checker_actor,
            "at": _now_iso(),
            "output_tail": normalize_output(result.output)[-500:]}
        if result.ok and not override:
            self.checkpoint()
            raise RedFirstError(
                "green-start refused: verify passed before any fix; "
                "the acceptance check proves nothing (pass "
                "override=True with a reason to proceed, recorded)")
        if result.ok and override:
            if not override_reason:
                raise RedFirstError(
                    "green-start override requires a recorded reason")
            self.red_override = {"by": checker_actor,
                                 "reason": override_reason,
                                 "at": _now_iso()}
        self.last_verify_actor = checker_actor
        if State.RED_PROOF not in self.completed_stages:
            self.completed_stages.append(State.RED_PROOF)
        self.checkpoint()
        return result

    def plan(self, plan_text: str, actor: str = "planner") -> None:
        if self.state != State.RED_PROOF:
            raise InvalidTransition(
                f"plan requires RED_PROOF first, currently {self.state}")
        self._round_guards("pre-plan")
        self.plan_text = plan_text
        self.transition(State.PLAN, f"plan by {actor}")
        if State.PLAN not in self.completed_stages:
            self.completed_stages.append(State.PLAN)
        self.checkpoint()

    def act(self, actor: str, cmd: Optional[Sequence[str]] = None,
            fn: Optional[Callable[[], object]] = None,
            changed_files: Optional[Iterable[str]] = None,
            tokens: int = 0, cost_usd: float = 0.0,
            simulated: bool = False) -> Optional[CommandResult]:
        """One ACT round: guards -> denylist scan -> run -> meter -> guards."""
        if self.state not in (State.PLAN, State.FEEDBACK, State.FAIL):
            raise InvalidTransition(
                f"act requires PLAN/FEEDBACK/FAIL, currently {self.state}")
        if cmd is None and fn is None:
            raise HarnessError("act needs a cmd argv list or a callable")
        self._round_guards("pre-act")
        hits = match_denylist(changed_files or [], self.denylist)
        if hits:
            self.denylist_hits.extend(
                [{"file": f, "pattern": p, "at": _now_iso()}
                 for f, p in hits])
            self.forced_human_gate = True
            self.rigor = "L3"      # denylist hit forces full rigor
        self.budget.used_iterations += 1
        self.transition(State.ACT, f"act by {actor}")
        self.last_act_actor = actor
        result = None
        if cmd is not None:
            result = self.run_command(cmd)
        if fn is not None:
            fn()
        self.report_usage(tokens=tokens, cost_usd=cost_usd,
                          duration_s=result.duration_s if result else 0.0,
                          simulated=simulated, phase="act")
        self.checkpoint()
        self._round_guards("post-act")
        return result

    def verify(self, checker_actor: str, tokens: int = 0,
               cost_usd: float = 0.0, simulated: bool = False
               ) -> CommandResult:
        """One VERIFY round. Maker != checker is enforced before running.

        Pass -> GATE. Fail -> FAIL (then feedback() -> ACT). The same
        normalized failure signature stall_threshold times in a row ->
        STALL -> ESCALATE.
        """
        if self.state != State.ACT:
            raise InvalidTransition(
                f"verify requires ACT, currently {self.state}")
        if checker_actor == self.last_act_actor:
            raise MakerCheckerError(
                f"maker-checker violation: actor {checker_actor!r} both "
                f"acted and tried to verify")
        self._round_guards("pre-verify")
        self.transition(State.VERIFY, f"verify by {checker_actor}")
        self.last_verify_actor = checker_actor
        result = self.run_command(self.verify_cmd)
        self.report_usage(tokens=tokens, cost_usd=cost_usd,
                          duration_s=result.duration_s,
                          simulated=simulated, phase="verify")
        self._round_guards("post-verify")
        if result.ok:
            self._stall_signatures = []
            if State.VERIFY not in self.completed_stages:
                self.completed_stages.append(State.VERIFY)
            self.transition(State.GATE, "verify passed")
            self.request_gate(self.approval_level)
        else:
            sig = stall_signature(result.output)
            self._stall_signatures.append(sig)
            recent = self._stall_signatures[-self.stall_threshold:]
            if len(recent) == self.stall_threshold and \
                    len(set(recent)) == 1:
                self.transition(State.STALL,
                                f"same failure signature x"
                                f"{self.stall_threshold}")
                self._escalate("stall: identical normalized verify "
                               "output repeated")
                self.checkpoint()
                raise HarnessError(
                    f"stall detected: identical normalized verify output "
                    f"{self.stall_threshold} times; loop ESCALATED")
            self.transition(State.FAIL,
                            f"verify failed (exit {result.exit_code})")
        self.checkpoint()
        return result

    def feedback(self, note: str = "") -> None:
        if self.state != State.FAIL:
            raise InvalidTransition(
                f"feedback requires FAIL, currently {self.state}")
        self.transition(State.FEEDBACK, note or "feeding failure back")

    # -- human gate -----------------------------------------------------------
    def request_gate(self, level: Optional[str] = None) -> dict:
        level = level or self.approval_level
        # A denylist hit forces a human gate at (at least) A2 strictness
        # for proxy purposes: a demo proxy can never satisfy it.
        self.gate = {"status": "PENDING", "level": level,
                     "approver": None, "scope": None, "proxy": None,
                     "decided_at": None}
        self.checkpoint()
        return self.gate

    def approve_gate(self, approver: str, scope: str,
                     proxy: bool = False) -> dict:
        """Record a gate approval: who, when, what scope, proxy or not.

        A demo proxy (proxy=True) is labelled as such and can NEVER pass
        an A2 (external/irreversible) gate, nor a denylist-forced gate.
        """
        if self.gate["status"] != "PENDING":
            raise ApprovalError(
                f"gate is {self.gate['status']}, not PENDING")
        if not approver or not scope:
            raise ApprovalError("approval needs an approver and a scope")
        if proxy and self.gate["level"] == "A2":
            raise ApprovalError(
                "demo proxy approval cannot pass an A2 gate; a real "
                "human must approve external/irreversible actions")
        if proxy and self.forced_human_gate:
            raise ApprovalError(
                "demo proxy approval cannot pass a denylist-forced "
                "human gate")
        self.gate.update({"status": "APPROVED", "approver": approver,
                          "scope": scope, "proxy": bool(proxy),
                          "decided_at": _now_iso()})
        self.checkpoint()
        return self.gate

    def reject_gate(self, approver: str, scope: str,
                    proxy: bool = False) -> dict:
        if self.gate["status"] != "PENDING":
            raise ApprovalError(
                f"gate is {self.gate['status']}, not PENDING")
        self.gate.update({"status": "REJECTED", "approver": approver,
                          "scope": scope, "proxy": bool(proxy),
                          "decided_at": _now_iso()})
        self.checkpoint()
        return self.gate

    # -- evidence -------------------------------------------------------------
    def add_claim(self, text: str, status: str = "pending",
                  source: Optional[str] = None,
                  source_verified: bool = False,
                  note: Optional[str] = None) -> Claim:
        claim = Claim(text=text, status=status, source=source,
                      source_verified=source_verified, note=note,
                      numeric_tokens=scan_numeric_claims(text))
        claim.validate()     # supported/waived rules enforced at entry
        self.claims.append(claim)
        self.checkpoint()
        return claim

    def check_evidence(self) -> None:
        """Pending claims and unbound numeric claims block DONE."""
        for claim in self.claims:
            claim.validate()
            if claim.status == "pending":
                raise EvidenceError(
                    f"pending claim blocks DONE: {claim.text!r}")
            if claim.numeric_tokens and not claim.source \
                    and claim.status != "waived":
                raise EvidenceError(
                    f"numeric claim {claim.numeric_tokens} in "
                    f"{claim.text!r} has no bound source")

    # -- lessons / RSI ----------------------------------------------------------
    def record_lesson(self, category: str, summary: str) -> Lesson:
        """Record a structured lesson. When the same category reaches
        >=2 occurrences, a promotion proposal is generated as PENDING
        for human approval. Nothing is ever written to a skill file
        automatically."""
        lesson = Lesson(category=category, summary=summary,
                        loop_id=self.loop_id)
        self.lessons.append(lesson)
        count = sum(1 for l in self.lessons if l.category == category)
        if count >= 2 and not any(
                p.category == category and p.status == "PENDING"
                for p in self.proposals):
            self.proposals.append(Proposal(
                category=category,
                summary=f"promote lesson '{category}' into a skill/"
                        f"constitution rule after human review",
                lesson_count=count))
        self.checkpoint()
        return lesson

    def decide_proposal(self, category: str, approver: str,
                        approve: bool = True, proxy: bool = False) -> Proposal:
        """Human decision on an RSI proposal. Approval only marks the
        proposal APPROVED -- applying it to a skill remains a separate
        human-owned step; this code never writes skill files."""
        for p in self.proposals:
            if p.category == category and p.status == "PENDING":
                if proxy:
                    raise ApprovalError(
                        "demo proxy cannot approve an RSI promotion")
                p.status = "APPROVED" if approve else "REJECTED"
                p.approver = approver
                self.checkpoint()
                return p
        raise ApprovalError(f"no PENDING proposal for {category!r}")

    # -- finish -----------------------------------------------------------------
    def done(self) -> None:
        if self.state != State.GATE:
            raise InvalidTransition(
                f"done requires GATE, currently {self.state}")
        self._round_guards("pre-done")
        if self.gate["status"] != "APPROVED":
            raise ApprovalError(
                f"human gate is {self.gate['status']}; DONE requires "
                f"an APPROVED gate")
        self.check_evidence()
        self.transition(State.DONE, "gate approved, evidence complete")
        if State.DONE not in self.completed_stages:
            self.completed_stages.append(State.DONE)
        self.checkpoint()
