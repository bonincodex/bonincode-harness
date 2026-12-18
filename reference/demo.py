"""End-to-end demo of the BCH reference harness.

Runs entirely in temporary directories. Demonstrates:
  1. red-first -> plan -> two act/verify rounds (fail, then pass)
     -> human gate (demo proxy, labelled proxy=True, A1 only) -> DONE
  2. kill-switch interception (per-loop PAUSE marker -> HALTED)
  3. budget interception (simulated token usage hits cap -> ESCALATE)
  4. gate-tamper interception (verify script edited -> HALTED)

Token/cost figures are SIMULATED caller-reported values, labelled as
such in the metering records; no model is called and nothing is spent.

Run from reference/:  python3 demo.py
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from harness import (  # noqa: E402
    Budget, BudgetExceeded, GateTamperError, Harness, KillSwitchError,
    State,
)

PY = sys.executable
VERIFY_SCRIPT = (
    "import pathlib, sys\n"
    "p = pathlib.Path('solution.txt')\n"
    "ok = p.exists() and p.read_text().strip() == '42'\n"
    "print('solution ok' if ok else 'solution wrong')\n"
    "sys.exit(0 if ok else 1)\n"
)


def fresh_loop(tmp: str, **kw) -> Harness:
    workdir = Path(tmp)
    (workdir / "verify.py").write_text(VERIFY_SCRIPT)
    kw.setdefault("verify_cmd", [PY, "verify.py"])
    kw.setdefault("gate_files", ["verify.py"])
    kw.setdefault("denylist", ["**/auth/**", ".env*"])
    return Harness(workdir, **kw)


def log(msg: str) -> None:
    print(f"[demo] {msg}")


def demo_happy_path() -> None:
    log("=== 1. red-first -> two repair rounds -> gate -> DONE ===")
    with tempfile.TemporaryDirectory() as tmp:
        h = fresh_loop(tmp, budget=Budget(max_iterations=5,
                                          max_tokens=10_000,
                                          max_cost_usd=1.0),
                       model_capability="weak", risk="medium")
        log(f"rigor={h.rigor} (weak model x medium risk)")
        result = h.red_proof(checker_actor="checker")
        log(f"RED_PROOF: verify failed as required "
            f"(exit={result.exit_code}) state={h.state}")

        h.plan("write 42 into solution.txt", actor="planner")
        log(f"PLAN recorded, state={h.state}")

        # Round 1: wrong fix (simulated usage, labelled simulated=True).
        h.act(actor="maker",
              fn=lambda: (Path(tmp) / "solution.txt").write_text("7"),
              changed_files=["solution.txt"],
              tokens=800, cost_usd=0.01, simulated=True)
        result = h.verify(checker_actor="checker", tokens=200,
                          cost_usd=0.002, simulated=True)
        log(f"round 1 VERIFY exit={result.exit_code} state={h.state} "
            f"(maker != checker enforced)")
        h.feedback("expected 42, got 7")

        # Round 2: correct fix.
        h.act(actor="maker",
              fn=lambda: (Path(tmp) / "solution.txt").write_text("42"),
              changed_files=["solution.txt"],
              tokens=600, cost_usd=0.008, simulated=True)
        result = h.verify(checker_actor="checker", tokens=200,
                          cost_usd=0.002, simulated=True)
        log(f"round 2 VERIFY exit={result.exit_code} state={h.state} "
            f"gate={h.gate['status']}")

        h.add_claim("verify command exited 0 in round 2",
                    status="supported",
                    source="verify.py exit code (machine evidence)",
                    source_verified=True)
        # Demo proxy approval: labelled proxy=True; only valid at A1.
        # An A2 (publish/push/spend) gate would refuse a proxy.
        gate = h.approve_gate("demo-proxy", "demo run only", proxy=True)
        log(f"GATE {gate['status']} approver={gate['approver']} "
            f"proxy={gate['proxy']} scope={gate['scope']!r}")
        h.done()
        log(f"state={h.state} iterations={h.budget.used_iterations} "
            f"tokens(simulated)={h.budget.used_tokens} "
            f"cost_usd(simulated)={h.budget.used_cost_usd:.3f}")
        assert h.state == State.DONE
        trail = " -> ".join(["INIT"] + [x["to"] for x in h.history])
        log(f"state trail: {trail}")


def demo_kill_switch() -> None:
    log("=== 2. kill switch interception ===")
    with tempfile.TemporaryDirectory() as tmp:
        h = fresh_loop(tmp)
        h.red_proof(checker_actor="checker")
        h.plan("anything")
        h.local_kill_marker.write_text("pause\n")
        try:
            h.act(actor="maker", fn=lambda: None)
            raise AssertionError("kill switch did not fire")
        except KillSwitchError as exc:
            log(f"intercepted: {exc} state={h.state}")
        assert h.state == State.HALTED


def demo_budget() -> None:
    log("=== 3. budget interception (simulated usage) ===")
    with tempfile.TemporaryDirectory() as tmp:
        h = fresh_loop(tmp, budget=Budget(max_tokens=1_000))
        h.red_proof(checker_actor="checker")
        h.plan("anything")
        try:
            h.act(actor="maker", fn=lambda: None, tokens=1_500,
                  simulated=True)
            raise AssertionError("budget did not fire")
        except BudgetExceeded as exc:
            log(f"intercepted: {exc} state={h.state}")
        assert h.state == State.ESCALATE


def demo_gate_tamper() -> None:
    log("=== 4. gate tamper interception ===")
    with tempfile.TemporaryDirectory() as tmp:
        h = fresh_loop(tmp)
        h.red_proof(checker_actor="checker")
        h.plan("anything")
        # Maker tries to weaken the acceptance check mid-loop.
        (Path(tmp) / "verify.py").write_text("import sys; sys.exit(0)\n")
        try:
            h.act(actor="maker", fn=lambda: None)
            raise AssertionError("gate tamper did not fire")
        except GateTamperError as exc:
            log(f"intercepted: {exc} state={h.state}")
        assert h.state == State.HALTED


def main() -> int:
    demo_happy_path()
    demo_kill_switch()
    demo_budget()
    demo_gate_tamper()
    log("ALL DEMOS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
