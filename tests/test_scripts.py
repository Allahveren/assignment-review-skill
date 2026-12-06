"""Tests for the helper scripts, using fictional data only.

Run from the repository root: python3 -m unittest discover -s tests -v
Writes only to temporary folders; uses no network.
"""
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from check_report import check, expected_score  # noqa: E402
from publish_plan import make_plan, validate  # noqa: E402

EXAMPLE = json.loads((ROOT / "assets" / "results_example.json").read_text(encoding="utf-8"))


def data():
    return copy.deepcopy(EXAMPLE)


def student(d, name):
    return next(s for s in d["students"] if s["name"] == name)


def has(problems, text):
    return any(text in p for p in problems)


class Scoring(unittest.TestCase):
    def test_example_is_clean(self):
        self.assertEqual(check(data()), [])

    def test_fully_correct(self):  # scenario 1
        self.assertEqual(expected_score([1] * 10, [1] * 10, 10, 0.5), 10)

    def test_partially_completed(self):  # scenario 2
        self.assertEqual(expected_score([1, 1, 0.5, 0, 0], [1] * 5, 10, 0.5), 5)

    def test_warning_does_not_deduct(self):  # scenario 7: Leyla has a warning, score comes only from shares
        d = data()
        s = student(d, "Leyla Mammadova")
        s["issues"].append({"type": "warning", "task": "Part 1", "where": "Sheet 1, A1", "what": "font"})
        s["warning"] += 1
        self.assertEqual(check(d), [])

    def test_error_deducts_through_share(self):  # scenario 8
        d = data()
        student(d, "Leyla Mammadova")["score"] = 10  # ignores the 0.5 share of part 9
        self.assertTrue(has(check(d), "should be 9.5"))

    def test_weights_and_100_scale(self):
        self.assertEqual(expected_score([1, 0.5, 1], [2, 1, 1], 100, 1), 88)  # 87.5 rounds to 88

    def test_rounding_10_scale(self):
        self.assertEqual(expected_score([1, 1, 0.5], [1, 1, 1], 10, 0.5), 8.5)  # 8.33 -> 8.5

    def test_quarter_shares_only_when_allowed(self):
        d = data()
        s = student(d, "Leyla Mammadova")
        s["part_scores"][8] = 0.75
        self.assertTrue(has(check(d), "part shares must be one of"))
        d["allowed_shares"] = [0, 0.25, 0.5, 0.75, 1]
        s["score"] = 10  # 9.75 rounds to 10 with step 0.5
        self.assertEqual(check(d), [])

    def test_bonus_kept_separate(self):
        d = data()
        d["bonus_max"] = 2
        s = student(d, "Leyla Mammadova")
        s["bonus_share"], s["bonus_points"] = 0.5, 1
        self.assertEqual(check(d), [])
        s["bonus_points"] = 2
        self.assertTrue(has(check(d), "bonus_points should be 1"))

    def test_calculation_mismatch(self):  # scenario 18
        d = data()
        student(d, "Rashad Aliyev")["score"] = 9
        self.assertTrue(has(check(d), "should be 8.5"))


class Statuses(unittest.TestCase):
    def test_missing_gets_zero_by_default(self):  # scenario 9
        d = data()
        student(d, "Tural Ismayilov")["score"] = None
        self.assertTrue(has(check(d), "score should be 0"))

    def test_missing_blank_policy(self):
        d = data()
        d["missing_policy"] = "blank"
        student(d, "Tural Ismayilov")["score"] = None
        self.assertEqual(check(d), [])

    def test_late_needs_delay(self):  # scenario 10
        d = data()
        del student(d, "Aysel Guliyeva")["late_by"]
        self.assertTrue(has(check(d), "without the delay time"))

    def test_extension_has_no_score(self):
        d = data()
        student(d, "Kamran Hasanov")["score"] = 0
        self.assertTrue(has(check(d), "must have no score"))

    def test_roster_and_duplicates(self):  # scenario 17
        d = data()
        d["students"].append(copy.deepcopy(student(d, "Leyla Mammadova")))
        d["students"].append({"name": "Unknown Person", "status": "submitted", "part_scores": [1] * 10, "score": 10,
                              "feedback": "x"})
        p = check(d)
        self.assertTrue(has(p, "Duplicate students"))
        self.assertTrue(has(p, "Not in roster"))


class Findings(unittest.TestCase):
    def test_error_must_name_requirement(self):  # scenarios 3, 6
        d = data()
        del student(d, "Leyla Mammadova")["issues"][0]["requirement"]
        self.assertTrue(has(check(d), "does not name the violated requirement"))

    def test_untaught_topic_is_error_with_syllabus_reference(self):  # scenario 5
        issue = student(data(), "Rashad Aliyev")["issues"][2]
        self.assertEqual(issue["type"], "error")
        self.assertIn("Syllabus", issue["requirement"])

    def test_counts_match_issues(self):
        d = data()
        student(d, "Rashad Aliyev")["error"] = 2
        self.assertTrue(has(check(d), "error(s) counted"))


class Suspicion(unittest.TestCase):
    def test_similar_pair_has_evidence(self):  # scenario 11
        a, b = student(data(), "Rashad Aliyev"), student(data(), "Aysel Guliyeva")
        self.assertEqual(a["suspicion"]["similar_to"], ["Aysel Guliyeva"])
        self.assertEqual(b["suspicion"]["similar_to"], ["Rashad Aliyev"])
        self.assertTrue(a["suspicion"]["evidence"])

    def test_no_percentages(self):
        d = data()
        student(d, "Rashad Aliyev")["suspicion"] = {"percent": 82}
        self.assertTrue(has(check(d), "not a percentage"))

    def test_medium_without_evidence_rejected(self):  # scenario 12
        d = data()
        student(d, "Leyla Mammadova")["suspicion"] = {"level": "medium", "evidence": []}
        self.assertTrue(has(check(d), "needs observable evidence"))


class History(unittest.TestCase):
    def test_no_trend_without_history(self):  # scenario 14
        d = data()
        student(d, "Aysel Guliyeva")["analysis"]["trend"] = "Improving"
        self.assertTrue(has(check(d), "fewer than 2 earlier sessions"))

    def test_recurring_mistake_recorded(self):  # scenario 13
        self.assertIn("sessions 1, 2, 3", student(data(), "Rashad Aliyev")["analysis"]["recurring"])


class Publishing(unittest.TestCase):
    def test_plan_valid_but_not_approved(self):  # scenario 19
        plan = make_plan(data())
        self.assertEqual(validate(plan), [])
        self.assertTrue(has(validate(plan, require_approval=True), "has not approved"))
        plan["approved"] = True
        self.assertEqual(validate(plan, require_approval=True), [])

    def test_no_grade_for_extension(self):
        plan = make_plan(data())
        entry = next(e for e in plan["entries"] if e["student"] == "Kamran Hasanov")
        self.assertIsNone(entry["grade"])

    def test_comment_without_suspicion_or_names(self):
        plan = make_plan(data())
        plan["entries"][0]["comment"] = "Looks copied from Rashad Aliyev, 80%."
        p = validate(plan)
        self.assertTrue(has(p, "mentions copying"))
        self.assertTrue(has(p, "names another student"))

    def test_repeated_generic_comment(self):
        plan = make_plan(data())
        for e in plan["entries"][:2]:
            e["comment"] = "Good work, keep practising the topics of this session."
        self.assertTrue(has(validate(plan), "same comment"))


class Scripts(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / args[0]), *args[1:]],
                              capture_output=True, text=True, timeout=60)

    def test_unsafe_python_is_not_run(self):  # scenario 16
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "s.py"
            marker = Path(tmp) / "ran.txt"
            f.write_text(f"import os\nos.system('echo x > {marker}')\n")
            r = self.run_script("run_sandboxed.py", str(f))
            self.assertEqual(r.returncode, 3)
            self.assertFalse(marker.exists())

    def test_safe_python_runs_with_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok = Path(tmp) / "ok.py"
            ok.write_text("print(sum(range(1, 11)))\n")
            self.assertIn("55", self.run_script("run_sandboxed.py", str(ok)).stdout)
            loop = Path(tmp) / "loop.py"
            loop.write_text("while True:\n    pass\n")
            self.assertEqual(self.run_script("run_sandboxed.py", str(loop), "--timeout", "2").returncode, 4)

    def test_build_refuses_bad_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = data()
            student(d, "Rashad Aliyev")["score"] = 9
            src = Path(tmp) / "r.json"
            src.write_text(json.dumps(d))
            out = Path(tmp) / "r.xlsx"
            r = self.run_script("build_report.py", str(src), str(out))
            self.assertEqual(r.returncode, 1)
            self.assertFalse(out.exists())

    def test_build_report_has_three_sheets_and_figures(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("openpyxl not installed")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "r.xlsx"
            r = self.run_script("build_report.py", str(ROOT / "assets" / "results_example.json"), str(out))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            wb = openpyxl.load_workbook(out)
            self.assertEqual(len(wb.sheetnames), 3)
            figures = [c.value for c in wb.worksheets[0][2]][:6]
            self.assertEqual(figures, [5, 3, 1, 6.88, 9.5, 0])  # extension excluded from the average

    def test_init_memory_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.run_script("init_memory.py", tmp)
            f = Path(tmp) / "memory" / "students.json"
            f.write_text('{"kept": true}')
            self.run_script("init_memory.py", tmp)
            self.assertEqual(json.loads(f.read_text()), {"kept": True})
            self.assertIn("memory/", (Path(tmp) / ".gitignore").read_text())


if __name__ == "__main__":
    unittest.main()
