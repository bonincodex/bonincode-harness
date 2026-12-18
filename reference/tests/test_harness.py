"""Tests for the BCH reference harness. Every governance mechanism gets
at least one positive and one negative case with real assertions.

Run from reference/:  python3 -m unittest discover -s tests -v
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from harness import (  # noqa: E402
    ApprovalError, Budget, BudgetExceeded, Claim, CommandTimeout,
    EvidenceError, GateTamperError, Harness, HarnessError,
    InvalidTransition, KillSwitchError, MakerCheckerError, RedFirstError,
    State, UnsafeCommandError, compute_rigor, match_denylist,
    normalize_output, sanitized_env, scan_numeric_claims, stall_signature,
)

PY = sys.executable

VERIFY_SCRIPT = (
    "import pathlib, sys\n"
    "p = pathlib.Path('solution.txt')\n"
    "ok = p.exists() and p.read_text().strip() == '42'\n"
    "print('solution ok' if ok else 'solution wrong at 2026-01-01T00:00:00Z')\n"
    "sys.exit(0 if ok else 1)\n"
)


class HarnessTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.workdir = Path(self._tmp.name)
        (self.workdir / "verify.py").write_text(VERIFY_SCRIPT)

    def tearDown(self):
        self._tmp.cleanup()

    def make(self, **kw):
        kw.setdefault("verify_cmd", [PY, "verify.py"])
        kw.setdefault("gate_files", ["verify.py"])
        return Harness(self.workdir, **kw)

    def to_plan(self, h):
        h.red_proof(checker_actor="checker")
        h.plan("write 42 into solution.txt")
        return h

    def solve(self, h, actor="maker"):
        return h.act(actor=actor,
                     fn=lambda: (self.workdir / "solution.txt")
                     .write_text("42"),
                     changed_files=["solution.txt"])


class TestStateMachine(HarnessTestCase):
    def test_happy_path_states(self):
        h = self.to_plan(self.make())
        self.solve(h)
        self.assertEqual(h.state, State.ACT)
        h.verify(checker_actor="checker")
        self.assertEqual(h.state, State.GATE)
        h.approve_gate("bonin", "demo scope")
        h.done()
        self.assertEqual(h.state, State.DONE)
        trail = [x["to"] for x in h.history]
        self.assertEqual(trail, [State.RED_PROOF, State.PLAN, State.ACT,
                                 State.VERIFY, State.GATE, State.DONE])

    def test_invalid_transition_rejected(self):
        h = self.make()
        with self.assertRaises(InvalidTransition):
            h.plan("skip red proof")
        with self.assertRaises(InvalidTransition):
            h.done()

    def test_fail_feedback_act_loop(self):
        h = self.to_plan(self.make())
        h.act(actor="maker",
              fn=lambda: (self.workdir / "solution.txt").write_text("7"),
              changed_files=["solution.txt"])
        result = h.verify(checker_actor="checker")
        self.assertFalse(result.ok)
        self.assertEqual(h.state, State.FAIL)
        h.feedback("expected 42, got 7")
        self.assertEqual(h.state, State.FEEDBACK)
        self.solve(h)
        h.verify(checker_actor="checker")
        self.assertEqual(h.state, State.GATE)


class TestRedFirst(HarnessTestCase):
    def test_red_first_failure_accepted(self):
        h = self.make()
        result = h.red_proof(checker_actor="checker")
        self.assertNotEqual(result.exit_code, 0)
        self.assertEqual(h.state, State.RED_PROOF)
        self.assertEqual(h.red_proof_result["exit_code"], result.exit_code)

    def test_green_start_refused(self):
        (self.workdir / "solution.txt").write_text("42")
        h = self.make()
        with self.assertRaises(RedFirstError):
            h.red_proof(checker_actor="checker")

    def test_green_start_override_recorded(self):
        (self.workdir / "solution.txt").write_text("42")
        h = self.make()
        h.red_proof(checker_actor="checker", override=True,
                    override_reason="pre-existing correct fixture")
        self.assertEqual(h.red_override["reason"],
                         "pre-existing correct fixture")
        self.assertEqual(h.red_override["by"], "checker")

    def test_green_start_override_needs_reason(self):
        (self.workdir / "solution.txt").write_text("42")
        h = self.make()
        with self.assertRaises(RedFirstError):
            h.red_proof(checker_actor="checker", override=True)


class TestBudget(HarnessTestCase):
    def test_budget_warning_at_80_percent(self):
        b = Budget(max_tokens=100)
        b.used_tokens = 85
        self.assertTrue(any("tokens" in w for w in b.warnings()))
        self.assertEqual(b.exceeded(), [])

    def test_token_budget_exhaustion_escalates(self):
        h = self.to_plan(self.make(budget=Budget(max_tokens=100)))
        with self.assertRaises(BudgetExceeded):
            h.act(actor="maker", fn=lambda: None, tokens=101,
                  simulated=True)
        self.assertEqual(h.state, State.ESCALATE)

    def test_cost_budget_exhaustion_escalates(self):
        h = self.to_plan(self.make(budget=Budget(max_cost_usd=1.0)))
        with self.assertRaises(BudgetExceeded):
            h.act(actor="maker", fn=lambda: None, cost_usd=1.5,
                  simulated=True)
        self.assertEqual(h.state, State.ESCALATE)

    def test_iteration_budget_pre_check(self):
        h = self.make(budget=Budget(max_iterations=1))
        self.to_plan(h)
        # The single allowed iteration may run and be verified...
        h.act(actor="maker",
              fn=lambda: (self.workdir / "solution.txt").write_text("7"))
        h.verify(checker_actor="checker")
        self.assertEqual(h.state, State.FAIL)
        h.feedback("wrong")
        # ...but at the cap, no new round may start (pre-act hard check).
        with self.assertRaises(BudgetExceeded):
            h.act(actor="maker", fn=lambda: None)
        self.assertEqual(h.state, State.ESCALATE)

    def test_duration_budget_exceeded(self):
        h = self.make(budget=Budget(max_duration_s=5))
        h.report_usage(duration_s=10, simulated=True)
        with self.assertRaises(BudgetExceeded):
            h.check_budget("test")
        self.assertEqual(h.state, State.ESCALATE)

    def test_metering_records_simulated_label(self):
        h = self.to_plan(self.make())
        h.act(actor="maker", fn=lambda: None, tokens=123, cost_usd=0.01,
              simulated=True)
        rec = [m for m in h.metering if m["phase"] == "act"][-1]
        self.assertEqual(rec["tokens"], 123)
        self.assertTrue(rec["simulated"])
        self.assertEqual(h.budget.used_tokens, 123)


class TestKillSwitch(HarnessTestCase):
    def test_per_loop_kill_marker_halts(self):
        h = self.to_plan(self.make())
        h.local_kill_marker.write_text("pause")
        with self.assertRaises(KillSwitchError):
            h.act(actor="maker", fn=lambda: None)
        self.assertEqual(h.state, State.HALTED)

    def test_global_kill_marker_halts(self):
        marker = self.workdir / "GLOBAL_PAUSE"
        h = self.make(global_kill_marker=str(marker))
        self.to_plan(h)
        marker.write_text("pause")
        with self.assertRaises(KillSwitchError):
            h.act(actor="maker", fn=lambda: None)
        self.assertEqual(h.state, State.HALTED)

    def test_no_marker_no_halt(self):
        h = self.to_plan(self.make())
        h.check_kill_switch()  # must not raise
        self.assertNotEqual(h.state, State.HALTED)


class TestGateImmutability(HarnessTestCase):
    def test_tampered_verify_script_halts(self):
        h = self.to_plan(self.make())
        (self.workdir / "verify.py").write_text("import sys; sys.exit(0)\n")
        with self.assertRaises(GateTamperError):
            h.act(actor="maker", fn=lambda: None)
        self.assertEqual(h.state, State.HALTED)

    def test_untampered_gate_file_passes(self):
        h = self.make()
        h.check_gate_integrity()  # must not raise
        self.assertIn("verify.py", h.gate_hashes)
        self.assertEqual(len(h.gate_hashes["verify.py"]), 64)

    def test_missing_gate_file_at_registration_rejected(self):
        with self.assertRaises(HarnessError):
            Harness(self.workdir, verify_cmd=[PY, "verify.py"],
                    gate_files=["nope.py"])


class TestDenylist(HarnessTestCase):
    def test_match_denylist_globs(self):
        hits = match_denylist(["src/auth/login.py", "src/util.py", ".env"],
                              ["**/auth/**", ".env*"])
        self.assertEqual({f for f, _ in hits},
                         {"src/auth/login.py", ".env"})

    def test_denylist_hit_forces_human_gate_and_l3(self):
        h = self.to_plan(self.make(denylist=["**/auth/**"],
                                   model_capability="strong",
                                   risk="low"))
        self.assertEqual(h.rigor, "L0")
        h.act(actor="maker", fn=lambda: None,
              changed_files=["src/auth/login.py"])
        self.assertTrue(h.forced_human_gate)
        self.assertEqual(h.rigor, "L3")
        self.assertEqual(h.denylist_hits[0]["file"], "src/auth/login.py")

    def test_proxy_cannot_pass_denylist_forced_gate(self):
        h = self.to_plan(self.make(denylist=["solution.txt"]))
        self.solve(h)
        h.verify(checker_actor="checker")
        with self.assertRaises(ApprovalError):
            h.approve_gate("demo", "scope", proxy=True)
        h.approve_gate("bonin", "reviewed auth change")
        self.assertEqual(h.gate["status"], "APPROVED")


class TestHumanGate(HarnessTestCase):
    def _at_gate(self, **kw):
        h = self.to_plan(self.make(**kw))
        self.solve(h)
        h.verify(checker_actor="checker")
        self.assertEqual(h.state, State.GATE)
        self.assertEqual(h.gate["status"], "PENDING")
        return h

    def test_approval_record_contents(self):
        h = self._at_gate()
        gate = h.approve_gate("bonin", "ship solution.txt")
        self.assertEqual(gate["status"], "APPROVED")
        self.assertEqual(gate["approver"], "bonin")
        self.assertEqual(gate["scope"], "ship solution.txt")
        self.assertFalse(gate["proxy"])
        self.assertIsNotNone(gate["decided_at"])

    def test_proxy_labelled_and_allowed_for_a1(self):
        h = self._at_gate(approval_level="A1")
        gate = h.approve_gate("demo-proxy", "demo only", proxy=True)
        self.assertTrue(gate["proxy"])

    def test_proxy_cannot_pass_a2(self):
        h = self._at_gate(approval_level="A2")
        with self.assertRaises(ApprovalError):
            h.approve_gate("demo-proxy", "publish", proxy=True)
        self.assertEqual(h.gate["status"], "PENDING")
        h.approve_gate("bonin", "publish")
        h.done()
        self.assertEqual(h.state, State.DONE)

    def test_rejected_gate_blocks_done(self):
        h = self._at_gate()
        h.reject_gate("bonin", "not ready")
        with self.assertRaises(ApprovalError):
            h.done()

    def test_pending_gate_blocks_done(self):
        h = self._at_gate()
        with self.assertRaises(ApprovalError):
            h.done()


class TestCheckpointResume(HarnessTestCase):
    def test_checkpoint_written_atomically(self):
        h = self.to_plan(self.make())
        data = json.loads(h.checkpoint_path.read_text())
        self.assertEqual(data["state"], State.PLAN)
        self.assertFalse(
            h.checkpoint_path.with_suffix(".json.tmp").exists())

    def test_resume_skips_valid_completed_stage(self):
        h = self.to_plan(self.make())
        (self.workdir / "plan.md").write_text("the plan")
        h.register_artifact(State.PLAN, "plan.md")
        h2 = self.make(resume=True)
        outcome = h2.last_resume_outcome
        self.assertIn(State.PLAN, outcome["skipped"])
        self.assertEqual(outcome["invalidated"], [])
        self.assertTrue(h2.should_skip(State.PLAN))

    def test_tampered_artifact_invalidates_downstream(self):
        h = self.to_plan(self.make())
        (self.workdir / "plan.md").write_text("the plan")
        (self.workdir / "out.txt").write_text("result")
        h.register_artifact(State.PLAN, "plan.md")
        h.register_artifact(State.ACT, "out.txt")
        (self.workdir / "plan.md").write_text("TAMPERED")
        h2 = self.make(resume=True)
        outcome = h2.last_resume_outcome
        self.assertIn(State.PLAN, outcome["invalidated"])
        self.assertIn(State.ACT, outcome["invalidated"])
        self.assertNotIn(State.PLAN, h2.completed_stages)
        self.assertEqual(h2.state, State.PLAN)


class TestStall(HarnessTestCase):
    def test_normalize_strips_noise(self):
        a = "\x1b[31mFAIL\x1b[0m at 2026-01-01T10:00:00Z took 1.23s"
        b = "FAIL at 2026-12-31T23:59:59Z took 9.99s"
        self.assertEqual(normalize_output(a), normalize_output(b))
        self.assertEqual(stall_signature(a), stall_signature(b))

    def test_repeated_same_failure_is_stall_then_escalate(self):
        h = self.to_plan(self.make(stall_threshold=3))
        for i in range(3):
            h.act(actor="maker",
                  fn=lambda: (self.workdir / "solution.txt")
                  .write_text("7"),
                  changed_files=["solution.txt"])
            if i < 2:
                h.verify(checker_actor="checker")
                self.assertEqual(h.state, State.FAIL)
                h.feedback("same failure")
            else:
                with self.assertRaises(HarnessError):
                    h.verify(checker_actor="checker")
        self.assertEqual(h.state, State.ESCALATE)
        self.assertIn(State.STALL, [x["to"] for x in h.history])

    def test_different_failures_do_not_stall(self):
        sigs = {stall_signature(f"error variant {i}") for i in range(3)}
        self.assertEqual(len(sigs), 3)


class TestEvidence(HarnessTestCase):
    def test_supported_claim_needs_verified_source(self):
        h = self.make()
        with self.assertRaises(EvidenceError):
            h.add_claim("tests pass", status="supported")
        with self.assertRaises(EvidenceError):
            h.add_claim("tests pass", status="supported",
                        source="some blog", source_verified=False)
        claim = h.add_claim("tests pass", status="supported",
                            source="unittest exit code 0",
                            source_verified=True)
        self.assertEqual(claim.status, "supported")

    def test_waived_claim_needs_note(self):
        h = self.make()
        with self.assertRaises(EvidenceError):
            h.add_claim("coverage", status="waived")
        h.add_claim("coverage", status="waived",
                    note="no coverage tool in reference skeleton")

    def test_pending_claim_blocks_done(self):
        h = self.to_plan(self.make())
        self.solve(h)
        h.verify(checker_actor="checker")
        h.approve_gate("bonin", "scope")
        h.add_claim("unverified assertion", status="pending")
        with self.assertRaises(EvidenceError):
            h.done()

    def test_numeric_claim_scan(self):
        tokens = scan_numeric_claims("accuracy improved 12.5% over 3 runs")
        self.assertIn("12.5%", tokens)
        self.assertIn("3", tokens)

    def test_numeric_claim_must_bind_source(self):
        claim = Claim(text="accuracy is 99%", status="supported",
                      source=None, source_verified=True,
                      numeric_tokens=scan_numeric_claims("accuracy is 99%"))
        with self.assertRaises(EvidenceError):
            claim.validate()
        h = self.make()
        with self.assertRaises(EvidenceError):
            h.add_claim("accuracy is 99%", status="supported",
                        source_verified=True)


class TestLessonsRSI(HarnessTestCase):
    def test_second_same_category_lesson_creates_pending_proposal(self):
        h = self.make()
        h.record_lesson("fabricated-figure", "model invented a percentage")
        self.assertEqual(h.proposals, [])
        h.record_lesson("fabricated-figure", "again invented a number")
        self.assertEqual(len(h.proposals), 1)
        self.assertEqual(h.proposals[0].status, "PENDING")
        self.assertEqual(h.proposals[0].lesson_count, 2)

    def test_proposal_never_auto_writes_skill(self):
        h = self.make()
        h.record_lesson("stall", "a")
        h.record_lesson("stall", "b")
        skills = list(self.workdir.rglob("SKILL.md"))
        self.assertEqual(skills, [])
        with self.assertRaises(ApprovalError):
            h.decide_proposal("stall", "demo", proxy=True)
        p = h.decide_proposal("stall", "bonin", approve=True)
        self.assertEqual(p.status, "APPROVED")
        self.assertEqual(list(self.workdir.rglob("SKILL.md")), [])


class TestAdaptiveRigor(HarnessTestCase):
    def test_rigor_matrix(self):
        self.assertEqual(compute_rigor("strong", "low"), "L0")
        self.assertEqual(compute_rigor("strong", "medium"), "L1")
        self.assertEqual(compute_rigor("medium", "medium"), "L2")
        self.assertEqual(compute_rigor("weak", "low"), "L2")
        self.assertEqual(compute_rigor("weak", "medium"), "L3")

    def test_risk_overrides_capability(self):
        self.assertEqual(compute_rigor("strong", "high"), "L3")
        self.assertEqual(compute_rigor("strong", "critical"), "L3")
        self.assertEqual(compute_rigor("strong", "low",
                                       risk_tags=["payments"]), "L3")
        self.assertEqual(compute_rigor("strong", "low",
                                       denylist_hit=True), "L3")


class TestMakerChecker(HarnessTestCase):
    def test_same_actor_verify_refused(self):
        h = self.to_plan(self.make())
        self.solve(h, actor="solo")
        with self.assertRaises(MakerCheckerError):
            h.verify(checker_actor="solo")
        self.assertEqual(h.state, State.ACT)

    def test_different_actor_verify_ok(self):
        h = self.to_plan(self.make())
        self.solve(h, actor="maker")
        result = h.verify(checker_actor="checker")
        self.assertTrue(result.ok)


class TestSafeExecution(HarnessTestCase):
    def test_string_command_refused(self):
        h = self.make()
        with self.assertRaises(UnsafeCommandError):
            h.run_command("echo hi")
        with self.assertRaises(UnsafeCommandError):
            Harness(self.workdir, verify_cmd="python verify.py")

    def test_env_whitelist_strips_secrets(self):
        env = sanitized_env({"PATH": "/usr/bin", "MY_API_KEY": "x",
                             "APP_SECRET": "y", "AUTH_TOKEN": "z",
                             "RANDOM_VAR": "w"})
        self.assertEqual(env, {"PATH": "/usr/bin"})

    def test_subprocess_env_has_no_secrets(self):
        os.environ["BCH_TEST_SECRET"] = "should-not-leak"
        try:
            h = self.make()
            result = h.run_command(
                [PY, "-c",
                 "import os; print('BCH_TEST_SECRET' in os.environ)"])
            self.assertEqual(result.stdout.strip(), "False")
        finally:
            del os.environ["BCH_TEST_SECRET"]

    def test_cwd_escape_refused(self):
        h = self.make()
        with self.assertRaises(UnsafeCommandError):
            h.run_command([PY, "-c", "pass"], cwd="../")

    def test_command_timeout(self):
        h = self.make(command_timeout_s=0.2)
        with self.assertRaises(CommandTimeout):
            h.run_command([PY, "-c", "import time; time.sleep(5)"])


if __name__ == "__main__":
    unittest.main()
