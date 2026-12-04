"""Unit tests for the deterministic scripts in qe-workflow and dev-workflow.

Run from the repo root:  python3 -m unittest discover -s tests -v
Standard library only. No API key or network needed.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QE = ROOT / "qe-workflow"
DEV = ROOT / "dev-workflow"
QE_EX = QE / "examples" / "qe-artifacts" / "PAY-101"
DEV_EX = DEV / "examples" / "sdlc" / "PAY-101"


def run(script, *args, env=None, stdin=None, cwd=None):
    p = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True,
                       text=True, env=env, input=stdin, cwd=cwd)
    return p.returncode, p.stdout + p.stderr


class TmpMixin:
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_json(self, name, data):
        p = self.tmp / name
        p.write_text(json.dumps(data))
        return p


class ScoreGate(TmpMixin, unittest.TestCase):
    script = QE / "skills/us-quality-gate/scripts/score_gate.py"

    def base(self):
        return json.loads((QE_EX / "01-quality-report.json").read_text())

    def set_score(self, report, cid, score):
        for c in report["criteria"]:
            if c["id"] == cid:
                c["score"] = score
        return report

    def test_example_passes(self):
        code, out = run(self.script, QE_EX / "01-quality-report.json")
        self.assertEqual(code, 0, out)

    def test_hard_fail_on_acceptance_criteria(self):
        p = self.write_json("r.json", self.set_score(self.base(), "acceptance_criteria", 1))
        code, out = run(self.script, p)
        self.assertEqual(code, 1)
        self.assertIn("hard fail", out)

    def test_na_not_allowed(self):
        p = self.write_json("r.json", self.set_score(self.base(), "testability", None))
        self.assertEqual(run(self.script, p)[0], 2)

    def test_na_allowed_drops_weight(self):
        p = self.write_json("r.json", self.set_score(self.base(), "ux_reference", None))
        code, out = run(self.script, p)
        self.assertEqual(code, 0, out)

    def test_out_of_range(self):
        p = self.write_json("r.json", self.set_score(self.base(), "role_and_value", 7))
        self.assertEqual(run(self.script, p)[0], 2)


class CheckDor(TmpMixin, unittest.TestCase):
    script = QE / "skills/definition-of-ready/scripts/check_dor.py"

    def test_example_blocks_on_unknown(self):
        code, out = run(self.script, QE_EX / "02-dor-result.json")
        self.assertEqual(code, 1)
        self.assertIn("test_data_identified", out)

    def test_all_met_is_ready(self):
        d = json.loads((QE_EX / "02-dor-result.json").read_text())
        for c in d["conditions"]:
            c["status"] = "met"
        self.assertEqual(run(self.script, self.write_json("d.json", d))[0], 0)

    def platform_result(self):
        d = json.loads((QE_EX / "02-dor-result.json").read_text())
        d["conditions"] = [c for c in d["conditions"] if c["id"] != "designs_available"]
        d["conditions"] += [
            {"id": "rollback_plan_identified", "status": "not_met", "evidence": "none yet"},
            {"id": "observability_identified", "status": "unknown", "evidence": ""},
        ]
        return d

    def test_team_checklist_used(self):
        p = self.write_json("d.json", self.platform_result())
        code, out = run(self.script, p, "--team", "platform", "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("rollback_plan_identified: not_met", out)
        self.assertIn("warning (optional): observability_identified", out)
        self.assertEqual(json.loads(p.read_text())["team"], "platform")

    def test_team_from_result_and_env(self):
        d = self.platform_result()
        self.assertIn("team=platform", run(self.script, self.write_json("a.json", dict(d, team="platform")))[1])
        env = dict(os.environ, QE_TEAM="platform")
        self.assertIn("team=platform", run(self.script, self.write_json("b.json", d), env=env)[1])

    def test_default_checklist_rejects_platform_result(self):
        env = {k: v for k, v in os.environ.items() if k != "QE_TEAM"}
        code, out = run(self.script, self.write_json("d.json", self.platform_result()), env=env)
        self.assertEqual(code, 2)
        self.assertIn("designs_available", out)

    def test_unknown_team_invalid(self):
        code, out = run(self.script, QE_EX / "02-dor-result.json", "--team", "nope")
        self.assertEqual(code, 2)
        self.assertIn("known: default, platform", out)

    def test_conflicting_team_invalid(self):
        d = dict(self.platform_result(), team="platform")
        self.assertEqual(run(self.script, self.write_json("d.json", d), "--team", "default")[0], 2)

    def test_fix_plan(self):
        plan_path = self.tmp / "plan.json"
        code, out = run(self.script, self.write_json("d.json", self.platform_result()),
                        "--team", "platform", "--fix-plan", plan_path)
        self.assertEqual(code, 1, out)
        code, out = run(QE / "shared/scripts/validate.py", "dor-fix-plan", plan_path)
        self.assertEqual(code, 0, out)
        plan = json.loads(plan_path.read_text())
        by_cond = {a["condition"]: a for a in plan["actions"]}
        self.assertEqual([a["id"] for a in plan["actions"]], ["F1", "F2", "F3", "F4"])
        self.assertEqual(by_cond["test_data_identified"]["action"], "ask_user")
        self.assertEqual(by_cond["rollback_plan_identified"]["owner"], "Dev lead")
        self.assertEqual(by_cond["rollback_plan_identified"]["action"], "comment")
        self.assertEqual(by_cond["observability_identified"]["severity"], "warning")
        self.assertEqual(by_cond["*"]["action"], "add_label")

    def test_fix_plan_when_ready_has_no_label(self):
        d = json.loads((QE_EX / "02-dor-result.json").read_text())
        for c in d["conditions"]:
            c["status"] = "met"
        plan_path = self.tmp / "plan.json"
        self.assertEqual(run(self.script, self.write_json("d.json", d), "--fix-plan", plan_path)[0], 0)
        self.assertEqual(json.loads(plan_path.read_text())["actions"], [])


class CheckDod(TmpMixin, unittest.TestCase):
    script = QE / "skills/definition-of-done/scripts/check_dod.py"

    def dod(self, covered=5, passed=20, high=0):
        return {"story_id": "X", "metrics": {"ac_total": 5, "ac_covered_executed": covered, "tests_executed": 20,
                                             "tests_passed": passed, "open_defects": {"High": high}},
                "conditions": [{"id": i, "status": "met", "evidence": "e"} for i in
                               ["all_ac_covered", "pass_rate_met", "no_blocking_defects", "regression_executed",
                                "test_summary_published"]]}

    def test_done(self):
        self.assertEqual(run(self.script, self.write_json("d.json", self.dod()))[0], 0)

    def test_not_done_on_metrics(self):
        code, out = run(self.script, self.write_json("d.json", self.dod(covered=4, passed=18, high=1)))
        self.assertEqual(code, 1)
        for s in ("coverage", "pass rate", "high"):
            self.assertIn(s, out)


class Feasibility(TmpMixin, unittest.TestCase):
    script = QE / "skills/automation-feasibility/scripts/score_feasibility.py"

    def row(self, rec, rationale, f):
        keys = ["repeatability", "stability", "technical_feasibility", "business_risk", "effort"]
        return {"tc_id": "TC-001", "factors": dict(zip(keys, f)), "recommendation": rec, "rationale": rationale}

    def test_consistent(self):
        d = {"story_id": "X", "assessments": [self.row("automate", "core", [5, 4, 5, 5, 2])]}
        self.assertEqual(run(self.script, self.write_json("f.json", d))[0], 0)

    def test_unjustified_override_flagged(self):
        d = {"story_id": "X", "assessments": [self.row("automate", "nice", [2, 2, 2, 2, 4])]}
        self.assertEqual(run(self.script, self.write_json("f.json", d))[0], 1)

    def test_justified_override_ok(self):
        d = {"story_id": "X", "assessments": [self.row("automate", "OVERRIDE: regulatory", [2, 2, 2, 2, 4])]}
        self.assertEqual(run(self.script, self.write_json("f.json", d))[0], 0)


class TriageSummary(TmpMixin, unittest.TestCase):
    script = QE / "shared/scripts/triage_summary.py"

    def triage(self, confidence="high", sub_type="locator_drift"):
        return {"run_id": "1", "failures": [
            {"test": "a", "category": "test_bug", "sub_type": sub_type, "confidence": confidence,
             "evidence": "e", "route": "pipeline-self-heal"},
            {"test": "b", "category": "product_bug", "sub_type": "none", "confidence": "high",
             "evidence": "e", "route": "defect-raising"}]}

    def outputs(self, data):
        out_file = self.tmp / "gh_out"
        env = dict(os.environ, GITHUB_OUTPUT=str(out_file))
        code, _ = run(self.script, self.write_json("t.json", data), env=env)
        self.assertEqual(code, 0)
        return dict(l.split("=", 1) for l in out_file.read_text().split())

    def test_eligible(self):
        o = self.outputs(self.triage())
        self.assertEqual(o["heal_eligible"], "true")
        self.assertEqual(o["product_bugs"], "1")

    def test_low_confidence_downgraded(self):
        o = self.outputs(self.triage(confidence="low"))
        self.assertEqual(o["heal_eligible"], "false")
        self.assertEqual(o["needs_human"], "1")

    def test_disallowed_subtype_downgraded(self):
        self.assertEqual(self.outputs(self.triage(sub_type="assertion_outdated"))["heal_eligible"], "false")


class HealDiff(TmpMixin, unittest.TestCase):
    script = QE / "skills/pipeline-self-heal/scripts/check_heal_diff.py"

    def setUp(self):
        super().setUp()
        g = lambda *a: subprocess.run(["git", *a], cwd=self.tmp, check=True, capture_output=True)
        self.g = g
        g("init", "-q")
        g("config", "user.email", "t@example.com")
        g("config", "user.name", "t")
        (self.tmp / "tests/pages").mkdir(parents=True)
        (self.tmp / "src").mkdir()
        (self.tmp / "tests/pages/checkout.ts").write_text('export const promo = "#promo-input";\n')
        (self.tmp / "tests/promo.spec.ts").write_text('expect(total).toBe("18.00");\n')
        (self.tmp / "src/app.ts").write_text("export const x = 1;\n")
        g("add", "-A")
        g("commit", "-qm", "init")

    def check(self):
        self.g("add", "-A")
        return run(self.script, cwd=self.tmp)

    def test_locator_fix_ok(self):
        (self.tmp / "tests/pages/checkout.ts").write_text('export const promo = "[data-testid=promo]";\n')
        self.assertEqual(self.check()[0], 0)

    def test_assertion_change_rejected(self):
        (self.tmp / "tests/promo.spec.ts").write_text('expect(total).toBe("20.00");\n')
        self.assertEqual(self.check()[0], 1)

    def test_product_code_rejected(self):
        (self.tmp / "src/app.ts").write_text("export const x = 2;\n")
        self.assertEqual(self.check()[0], 1)


class CheckSdlc(TmpMixin, unittest.TestCase):
    script = DEV / "scripts/check_sdlc.py"
    tc = QE_EX / "03-test-cases.json"

    def test_example_chain_ok(self):
        self.assertEqual(run(self.script, "intent", DEV_EX / "intent.md")[0], 0)
        self.assertEqual(run(self.script, "spec", DEV_EX / "spec.md", "--intent", DEV_EX / "intent.md")[0], 0)
        code, out = run(self.script, "plan", DEV_EX / "plan.md", "--test-cases", self.tc, "--spec", DEV_EX / "spec.md")
        self.assertEqual(code, 0, out)

    def test_labelled_and_withdrawn_acs(self):
        p = self.tmp / "spec.md"
        text = (DEV_EX / "spec.md").read_text().replace("- AC-5: Only", "- AC-5 (withdrawn, PO 2026-11-21): Only")
        text = text.replace("- AC-6: Given", "- AC-6 (new): Given")
        p.write_text(text)
        self.assertEqual(run(self.script, "spec", p, "--intent", DEV_EX / "intent.md")[0], 0)
        plan = self.tmp / "plan.md"
        plan.write_text((DEV_EX / "plan.md").read_text().replace("- TC-007 (AC-6): PromoApiIT::TC-007\n", ""))
        code, out = run(self.script, "plan", plan, "--test-cases", self.tc, "--spec", p)
        self.assertEqual(code, 1)
        self.assertIn("AC-6", out)          # labelled AC is still recognised
        self.assertNotIn("AC-5 is not", out)  # withdrawn AC needs no coverage

    def test_template_intent_fails(self):
        self.assertEqual(run(self.script, "intent", DEV / "templates/intent.md")[0], 1)

    def test_dropped_ac_in_spec(self):
        p = self.tmp / "spec.md"
        p.write_text("\n".join(l for l in (DEV_EX / "spec.md").read_text().splitlines() if not l.startswith("- AC-5")))
        code, out = run(self.script, "spec", p, "--intent", DEV_EX / "intent.md")
        self.assertEqual(code, 1)
        self.assertIn("AC-5", out)

    def test_uncited_p1_and_uncovered_ac(self):
        p = self.tmp / "plan.md"
        p.write_text("\n".join(l for l in (DEV_EX / "plan.md").read_text().splitlines() if "TC-007" not in l))
        code, out = run(self.script, "plan", p, "--test-cases", self.tc, "--spec", DEV_EX / "spec.md")
        self.assertEqual(code, 1)
        self.assertIn("TC-007", out)
        self.assertIn("AC-6", out)

    def test_unknown_tc_cited(self):
        p = self.tmp / "plan.md"
        p.write_text((DEV_EX / "plan.md").read_text().replace("## Deviations", "- TC-999 (AC-1): ghost\n\n## Deviations"))
        code, out = run(self.script, "plan", p, "--test-cases", self.tc)
        self.assertEqual(code, 1)
        self.assertIn("TC-999", out)


class GuardEdits(TmpMixin, unittest.TestCase):
    script = DEV / "hooks/guard_edits.py"

    def setUp(self):
        super().setUp()
        (self.tmp / ".claude").mkdir()
        (self.tmp / "tests").mkdir()
        (self.tmp / "tests/a.spec.ts").write_text('expect(t).toBe("18.00");\nconst x = 1;\n')
        (self.tmp / ".claude/protected-paths").write_text("src/gen/**\n")

    def hook(self, tool, **ti):
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.tmp))
        env.pop("CLAUDE_FIX_MODE", None)
        return run(self.script, env=env, stdin=json.dumps({"tool_name": tool, "tool_input": ti}))[0]

    def test_product_edit_allowed(self):
        self.assertEqual(self.hook("Edit", file_path="src/app.ts", old_string="a", new_string="b"), 0)

    def test_protected_path_blocked(self):
        self.assertEqual(self.hook("Write", file_path="src/gen/M.java", content="x"), 2)

    def test_new_assertion_allowed(self):
        self.assertEqual(self.hook("Edit", file_path="tests/a.spec.ts", old_string="const x = 1;",
                                   new_string="const x = 1;\nexpect(x).toBe(1);"), 0)

    def test_assertion_change_blocked(self):
        self.assertEqual(self.hook("Edit", file_path="tests/a.spec.ts", old_string='expect(t).toBe("18.00");',
                                   new_string='expect(t).toBe("20.00");'), 2)

    def test_write_dropping_assertion_blocked(self):
        self.assertEqual(self.hook("Write", file_path="tests/a.spec.ts", content="const x = 1;\n"), 2)

    def test_fix_mode_blocks_any_test_edit(self):
        (self.tmp / ".claude/fix-mode").touch()
        self.assertEqual(self.hook("Edit", file_path="tests/a.spec.ts", old_string="const x = 1;",
                                   new_string="const x = 2;"), 2)

    def test_allow_marker(self):
        (self.tmp / ".claude/allow-assertion-edits").touch()
        self.assertEqual(self.hook("Edit", file_path="tests/a.spec.ts", old_string='expect(t).toBe("18.00");',
                                   new_string='expect(t).toBe("20.00");'), 0)


class ImportScores(TmpMixin, unittest.TestCase):
    script = QE / "evals/calibration/import_scores.py"
    crit = ["role_and_value", "acceptance_criteria", "testability", "business_rules_and_data", "scope_clarity",
            "dependencies_and_assumptions", "non_functional", "ux_reference"]

    def sheet(self, rows):
        p = self.tmp / "sheet.csv"
        lines = [",".join(["story_id", "scorer"] + self.crit + ["notes"])]
        lines += [",".join([sid, scorer] + vals + [""]) for sid, scorer, vals in rows]
        p.write_text("\n".join(lines) + "\n")
        return p

    def test_scores_become_cases(self):
        rows = [("CAL-01", "A", ["4", "4", "4", "3", "4", "3", "3", "4"]),
                ("CAL-04", "A", ["3", "4", "4", "4", "3", "3", "2", "NA"]),
                ("CAL-02", "A", ["1", "0", "1", "0", "0", "0", "NA", "NA"])]
        code, out = run(self.script, self.sheet(rows), "--out", self.tmp / "cases")
        self.assertEqual(code, 0, out)
        good = json.loads((self.tmp / "cases/CAL-01/expected.json").read_text())
        self.assertEqual(good["decision"], "pass")
        na = json.loads((self.tmp / "cases/CAL-04/expected.json").read_text())
        self.assertEqual(na["expected_na"], ["ux_reference"])
        bad = json.loads((self.tmp / "cases/CAL-02/expected.json").read_text())
        self.assertEqual(bad["decision"], "fail")
        self.assertIn("acceptance_criteria", bad["expected_hard_fail"])
        self.assertTrue((self.tmp / "cases/CAL-02/story.md").exists())

    def test_invalid_rows_skipped_and_reported(self):
        rows = [("CAL-05", "A", ["3", "3", "NA", "3", "3", "3", "3", "3"]),
                ("CAL-06", "A", ["", "3", "3", "3", "3", "3", "3", "3"])]
        code, out = run(self.script, self.sheet(rows), "--out", self.tmp / "cases")
        self.assertEqual(code, 1)
        self.assertIn("testability can't be NA", out)
        self.assertIn("blank", out)
        self.assertFalse((self.tmp / "cases/CAL-05").exists())

    def test_two_scorers_disagreement_reported(self):
        rows = [("CAL-01", "A", ["4", "4", "4", "3", "4", "3", "3", "4"]),
                ("CAL-01", "B", ["4", "1", "4", "3", "4", "3", "3", "4"])]
        code, out = run(self.script, self.sheet(rows), "--out", self.tmp / "cases")
        self.assertEqual(code, 0, out)
        self.assertIn("disagreement CAL-01.acceptance_criteria", out)


class EvalAgreement(TmpMixin, unittest.TestCase):
    script = QE / "evals/us-quality-gate/run_eval.py"

    def setUp(self):
        super().setUp()
        case = self.tmp / "cases/CAL-01"
        case.mkdir(parents=True)
        self.crit = {"role_and_value": 4, "acceptance_criteria": 4, "testability": 4, "business_rules_and_data": 3,
                     "scope_clarity": 4, "dependencies_and_assumptions": 3, "non_functional": 3, "ux_reference": 4}
        (case / "expected.json").write_text(json.dumps({"decision": "pass", "score_range": [80, 100],
                                                        "criteria": self.crit}))

    def result(self, scores, total=92.0, decision="pass"):
        d = self.tmp / "out/CAL-01/run-1/qe-artifacts/X"
        d.mkdir(parents=True, exist_ok=True)
        (d / "01-quality-report.json").write_text(json.dumps({
            "story_id": "CAL-01", "decision": decision, "total_score": total, "hard_fail_reasons": [],
            "criteria": [{"id": k, "score": v, "evidence": "x"} for k, v in scores.items()]}))
        return run(self.script, self.tmp / "out", "--cases", self.tmp / "cases")

    def test_full_agreement_passes(self):
        code, out = self.result(self.crit)
        self.assertEqual(code, 0, out)
        self.assertIn("agree=100%", out)

    def test_low_agreement_fails(self):
        code, out = self.result({k: 0 for k in self.crit}, total=85.0)
        self.assertEqual(code, 1)
        self.assertIn("agreement", out)


class CostEstimate(unittest.TestCase):
    script = ROOT / "tools/cost_estimate.py"

    def totals(self, *args):
        code, out = run(self.script, *args)
        self.assertEqual(code, 0, out)
        lines = [l for l in out.splitlines() if l.startswith("Total per")]
        return [[float(x) for x in l.split()[-3:]] for l in lines]

    def test_defaults_match_measured_demo_costs(self):
        per_story, per_month = self.totals()
        self.assertAlmostEqual(per_story[0], 5.92, places=2)   # measured column
        self.assertLessEqual(per_story[0], per_story[1])       # low >= measured
        self.assertLessEqual(per_story[1], per_story[2])       # high >= low

    def test_fewer_reviews_costs_less(self):
        three = self.totals("--reviews", "3")[0][0]
        one = self.totals("--reviews", "1")[0][0]
        self.assertAlmostEqual(three - one, 2 * 0.56, places=2)


class SchemasValidate(unittest.TestCase):
    script = QE / "shared/scripts/validate.py"

    def test_examples_valid(self):
        for schema, f in [("quality-report", "01-quality-report.json"), ("dor-result", "02-dor-result.json"),
                          ("test-cases", "03-test-cases.json")]:
            code, out = run(self.script, schema, QE_EX / f)
            self.assertEqual(code, 0, f"{f}: {out}")


FAKE_CLAUDE = """#!/usr/bin/env python3
import json, os, sys
open(os.environ["FAKE_ARGS"], "w").write(json.dumps({"argv": sys.argv[1:], "stdin": sys.stdin.read()}))
print(json.dumps({"subtype": os.environ.get("FAKE_SUBTYPE", "success"), "is_error": False,
                  "result": "done", "total_cost_usd": 0.42, "num_turns": 3, "session_id": "s1"}))
"""


class ClaudeRun(TmpMixin, unittest.TestCase):
    script = ROOT / "tools/claude_run.py"

    def setUp(self):
        super().setUp()
        self.fake = self.tmp / "fake_claude.py"
        self.fake.write_text(FAKE_CLAUDE)
        self.fake.chmod(0o755)
        self.logs = self.tmp / "logs"
        self.args_file = self.tmp / "args.json"

    def go(self, *args, cwd=None, **env_extra):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_RUN_BUDGET_USD"}
        env.update(CLAUDE_BIN=str(self.fake), FAKE_ARGS=str(self.args_file), **env_extra)
        return run(self.script, *args, env=env, cwd=cwd or self.tmp)

    def test_defaults_and_ledger(self):
        code, out = self.go("--name", "triage", "--log-dir", self.logs, "do it", "--", "--plugin-dir", "x")
        self.assertEqual(code, 0, out)
        sent = json.loads(self.args_file.read_text())
        argv = sent["argv"]
        self.assertEqual(sent["stdin"], "")
        self.assertEqual(argv[argv.index("--max-budget-usd") + 1], "5")
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")
        self.assertIn("--plugin-dir", argv)
        row = json.loads((self.logs / "cost-ledger.jsonl").read_text())
        self.assertEqual((row["name"], row["total_cost_usd"], row["ok"]), ("triage", 0.42, True))
        self.assertEqual((self.logs / "triage.md").read_text(), "done")

    def test_budget_from_option_and_env(self):
        self.go("--name", "a", "--log-dir", self.logs, "--budget", "1.5", "p")
        argv = json.loads(self.args_file.read_text())["argv"]
        self.assertEqual(argv[argv.index("--max-budget-usd") + 1], "1.5")
        self.go("--name", "b", "--log-dir", self.logs, "p", CLAUDE_RUN_BUDGET_USD="2")
        argv = json.loads(self.args_file.read_text())["argv"]
        self.assertEqual(argv[argv.index("--max-budget-usd") + 1], "2")

    def test_budget_hit_is_failure(self):
        code, _ = self.go("--name", "a", "--log-dir", self.logs, "p", FAKE_SUBTYPE="error_max_budget_usd")
        self.assertEqual(code, 1)
        self.assertFalse(json.loads((self.logs / "cost-ledger.jsonl").read_text())["ok"])

    def test_cannot_override_safety_flags(self):
        code, out = self.go("--name", "a", "--log-dir", self.logs, "p", "--", "--max-budget-usd", "999")
        self.assertEqual(code, 2)
        self.assertFalse(self.args_file.exists())

    def test_log_dir_in_repo_refused(self):
        repo = self.tmp / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
        code, out = self.go("--name", "a", "--log-dir", repo / "logs", "p", cwd=repo)
        self.assertEqual(code, 2)
        self.assertIn("git add -A", out)
        self.assertEqual(self.go("--name", "a", "--log-dir", repo / "logs", "--allow-log-in-repo", "p",
                                 cwd=repo)[0], 0)

    def test_summary(self):
        self.go("--name", "a", "--log-dir", self.logs, "p")
        self.go("--name", "b", "--log-dir", self.logs, "p")
        code, out = run(self.script, "--summary", self.logs)
        self.assertEqual(code, 0, out)
        self.assertIn("runs=2 failed=0 total=$0.84", out)


class Doctor(TmpMixin, unittest.TestCase):
    script = ROOT / "tools/doctor.py"

    def test_repo_is_healthy(self):
        code, out = run(self.script)
        self.assertEqual(code, 0, out)

    def test_project_without_hook_fails(self):
        code, out = run(self.script, "--project", self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("settings.json missing", out)

    def test_project_with_hook_ok(self):
        guard = DEV / "hooks/guard_edits.py"
        (self.tmp / ".claude").mkdir()
        self.write_json(".claude/settings.json", {"hooks": {"PreToolUse": [{
            "matcher": "Edit|MultiEdit|Write",
            "hooks": [{"type": "command", "command": f"python3 {guard}"}]}]}})
        (self.tmp / ".claude/fix-mode").touch()
        code, out = run(self.script, "--project", self.tmp)
        self.assertEqual(code, 0, out)
        self.assertIn("fix-mode is on", out)

    def test_hook_pointing_nowhere_fails(self):
        (self.tmp / ".claude").mkdir()
        self.write_json(".claude/settings.json", {"hooks": {"PreToolUse": [{
            "matcher": "Edit", "hooks": [{"type": "command", "command": "python3 /nope/guard_edits.py"}]}]}})
        code, out = run(self.script, "--project", self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("does not exist", out)


if __name__ == "__main__":
    unittest.main()
