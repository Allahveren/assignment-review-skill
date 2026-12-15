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
    def test_missing_has_no_score(self):  # scenario 9
        d = data()
        self.assertEqual(check(d), [])
        student(d, "Tural Ismayilov")["score"] = 0
        self.assertTrue(has(check(d), "must have no score"))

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

    def test_default_is_static_even_for_clean_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "ran.txt"
            ok = Path(tmp) / "ok.py"
            ok.write_text(f"print(1)\nx = 1 + 1\n")
            r = self.run_script("run_sandboxed.py", str(ok))
            self.assertEqual(r.returncode, 0)
            self.assertIn("NOT run", r.stdout)
            self.assertNotIn("--- stdout ---", r.stdout)

    def test_obfuscated_import_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "s.py"
            f.write_text("m = __import__('o' + 's')\nfrom subprocess import run\n")
            r = self.run_script("run_sandboxed.py", str(f))
            self.assertEqual(r.returncode, 3)
            self.assertIn("subprocess", r.stdout)

    def test_run_without_docker_does_not_crash_or_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "ran.txt"
            f = Path(tmp) / "ok.py"
            f.write_text(f"open({str(marker)!r}, 'w').write('x')\n")
            env = {"PATH": tmp}  # no docker on PATH
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "run_sandboxed.py"), str(f), "--run"],
                               capture_output=True, text=True, timeout=60, env=env)
            self.assertEqual(r.returncode, 5)
            self.assertIn("Docker is not available", r.stdout)
            self.assertNotIn("Traceback", r.stderr)
            self.assertFalse(marker.exists())

    def test_docker_command_is_isolated_and_portable(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import run_sandboxed
        cmd = " ".join(run_sandboxed.docker_cmd("/x"))
        for flag in ("--network none", "--read-only", "--cap-drop ALL", "--memory", "--pids-limit"):
            self.assertIn(flag, cmd)
        self.assertIn("--name", run_sandboxed.docker_cmd("/x", "abc"))
        self.assertIn("kill", (ROOT / "scripts" / "run_sandboxed.py").read_text())
        self.assertNotIn("preexec_fn", (ROOT / "scripts" / "run_sandboxed.py").read_text())
        self.assertNotIn("--allow-flagged", (ROOT / "scripts" / "run_sandboxed.py").read_text())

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

    def test_build_report_has_two_sheets_by_default_and_figures(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("openpyxl not installed")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "r.xlsx"
            r = self.run_script("build_report.py", str(ROOT / "assets" / "results_example.json"), str(out))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            wb = openpyxl.load_workbook(out)
            self.assertEqual(len(wb.sheetnames), 2)  # per-item feedback lives in the student files
            figures = [c.value for c in wb.worksheets[0][2]][:6]
            self.assertEqual(figures, [5, 3, 1, 9.17, 9.5, 8.5])  # extension and not submitted excluded from the average

    def test_build_report_neutralizes_formula_injection(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("openpyxl not installed")
        evil = ['=WEBSERVICE("http://example.invalid/x")', '+SUM(1,1)', '-2+3', '@SUM(1)',
                '=HYPERLINK("http://example.invalid","x")', "\t=1+1", "\r=1+1"]
        d = data()
        d["errors_sheet"] = True
        s0 = d["students"][0]
        s0["notes"], s0["feedback"] = evil[0], evil[1]
        s0.setdefault("issues", []).append({"task": "1", "where": evil[2], "what": evil[3], "comment": evil[4],
                         "correct_version": evil[5], "type": "error", "link": evil[6], "requirement": "R"})
        s0["error"] = s0.get("error", 0) + 1
        d["students"][1]["name"] = evil[0]
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "r.json", Path(tmp) / "r.xlsx"
            src.write_text(json.dumps(d))
            self.run_script("build_report.py", str(src), str(out))
            if not out.exists():  # a changed name may fail the consistency check; the text cells below still matter
                d["students"][1]["name"] = EXAMPLE["students"][1]["name"]
                src.write_text(json.dumps(d))
                r = self.run_script("build_report.py", str(src), str(out))
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            wb = openpyxl.load_workbook(out)
            seen = 0
            for ws in wb.worksheets:
                for row in ws.iter_rows():
                    for c in row:
                        if isinstance(c.value, str) and c.value.lstrip().startswith(("=", "+", "-", "@")) and len(c.value) > 3:
                            seen += 1
                            self.assertNotEqual(c.data_type, "f", f"{ws.title}!{c.coordinate} is a formula")
                            self.assertTrue(c.quotePrefix, f"{ws.title}!{c.coordinate} has no text prefix")
            self.assertGreaterEqual(seen, 5)

    def test_init_memory_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.run_script("init_memory.py", tmp)
            f = Path(tmp) / "memory" / "students.json"
            f.write_text('{"kept": true}')
            self.run_script("init_memory.py", tmp)
            self.assertEqual(json.loads(f.read_text()), {"kept": True})
            self.assertIn("memory/", (Path(tmp) / ".gitignore").read_text())


class LatePenaltyAndEarlierSessions(unittest.TestCase):
    def earlier(self, d, name):
        return next(e for e in d["earlier_sessions"] if e["name"] == name)

    def test_more_than_24h_late_is_penalised(self):
        d = data()
        e = self.earlier(d, "Aysel Guliyeva")
        e["score"], e["late_penalty"] = 9.5, 0  # forgot the deduction
        problems = check(d)
        self.assertTrue(has(problems, "late_penalty should be 1"))
        self.assertTrue(has(problems, "should be 8.5"))

    def test_up_to_24h_late_has_no_penalty(self):
        d = data()
        e = self.earlier(d, "Rashad Aliyev")
        e["late_hours"] = 24
        self.assertEqual(check(d), [])
        e["late_hours"], e["late_penalty"], e["score"] = 24.5, 1, 9
        self.assertEqual(check(d), [])

    def test_penalty_scales_and_never_below_zero(self):
        d = data()
        e = self.earlier(d, "Aysel Guliyeva")
        e["max_points"], e["score"], e["late_penalty"] = 100, 84, 10  # 7.5/8 of 100 rounds to 94, minus 10% of the scale
        self.assertEqual(check(d), [])
        e["part_scores"] = [0] * 8
        e["correct"], e["error"], e["issues"] = 0, 0, []
        e["score"] = 0
        self.assertEqual(check(d), [])  # 0 - 10 stays 0

    def test_custom_rule_from_settings(self):
        d = data()
        d["late_penalty"] = {"after_hours": 48, "points": 2}
        self.assertTrue(has(check(d), "late_penalty should be 0"))

    def test_late_needs_numeric_hours(self):
        d = data()
        del student(d, "Aysel Guliyeva")["late_hours"]
        self.assertTrue(has(check(d), "numeric late_hours"))

    def test_repeated_late_needs_submission_warning(self):
        d = data()
        student(d, "Aysel Guliyeva")["analysis"]["submission_warning"] = ""
        self.assertTrue(has(check(d), "repeated late submissions"))

    def test_earlier_work_must_be_in_roster(self):
        d = data()
        self.earlier(d, "Rashad Aliyev")["name"] = "Unknown Person"
        self.assertTrue(has(check(d), "not in the roster"))

    def test_earlier_work_needs_session(self):
        d = data()
        del self.earlier(d, "Rashad Aliyev")["session"]
        self.assertTrue(has(check(d), "no session name"))

    def test_plan_has_earlier_entries_and_validates(self):
        plan = make_plan(data())
        earlier = [e for e in plan["entries"] if e.get("session")]
        self.assertEqual(len(earlier), 2)
        self.assertEqual(validate(plan), [])

    def test_report_has_earlier_section_session_column_and_penalty(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("openpyxl not installed")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "r.xlsx"
            res = Path(tmp) / "res.json"
            d = data()
            d["errors_sheet"] = True
            res.write_text(json.dumps(d), encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_report.py"),
                                str(res), str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            wb = openpyxl.load_workbook(out)
            self.assertEqual(len(wb.sheetnames), 3)
            summary = [[c for c in row] for row in wb.worksheets[0].iter_rows(values_only=True)]
            flat = [str(c) for row in summary for c in row if c is not None]
            self.assertIn("Earlier sessions", flat)
            self.assertTrue(any("Late penalty: -1 (late by 30 h)" in c for c in flat))
            errors = list(wb.worksheets[1].iter_rows(values_only=True))
            self.assertEqual(errors[0][1], "Session")
            self.assertEqual({row[1] for row in errors[1:]}, {"Session 4", "Session 3", "Session 2"})
            self.assertEqual([c.value for c in wb.worksheets[0][2]][:6], [5, 3, 1, 9.17, 9.5, 8.5])  # earlier work leaves group figures alone


class WorkDir(unittest.TestCase):
    def test_new_then_clean(self):
        import workdir
        path = workdir.new()
        (path / "student.xlsx").write_text("x")
        self.assertEqual(workdir.clean(path), "")
        self.assertFalse(path.exists())

    def test_clean_refuses_unmarked_folder(self):
        import workdir
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "report.xlsx").write_text("x")
            self.assertIn("marker", workdir.clean(tmp))
            self.assertTrue((Path(tmp) / "report.xlsx").exists())

    def test_clean_refuses_when_cwd_inside(self):
        import workdir
        path = workdir.new()
        old = os.getcwd()
        try:
            os.chdir(path)
            self.assertIn("current directory", workdir.clean(path))
        finally:
            os.chdir(old)
            workdir.clean(path)


class AnnotateTests(unittest.TestCase):
    def setUp(self):
        try:
            import openpyxl  # noqa: F401
        except ImportError:
            self.skipTest("openpyxl not installed")

    def make(self, tmp):
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Sheet1"
        ws["A1"], ws["B1"], ws["C1"] = "x", "y", "=A1&B1"
        wb.create_sheet("Sheet2")["A1"] = "keep"
        src = Path(tmp) / "student.xlsx"
        wb.save(src)
        fb = {"labels": {"title": "Feedback", "correct": "Correct", "warning": "Warning", "error": "Error", "fix": "Correct version"},
              "score_line": "Score: 9 / 10",
              "sheets": {"Sheet1": {"summary": "Mostly right.", "items": [
                  {"type": "error", "where": "C1", "text": "=BAD() wrong range", "fix": "=A1&B1"},
                  {"type": "correct", "where": "A1", "text": "Fine"}]},
                         "Sheet2": {"items": [{"type": "warning", "where": "A1:A1", "text": "Minor"}]}}}
        fbp = Path(tmp) / "fb.json"
        fbp.write_text(json.dumps(fb), encoding="utf-8")
        return src, fbp

    def run_it(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "annotate_student_file.py"), *map(str, args)],
                              capture_output=True, text=True)

    def test_block_added_right_of_data_student_cells_untouched(self):
        import openpyxl
        with tempfile.TemporaryDirectory() as tmp:
            src, fbp = self.make(tmp)
            out = Path(tmp) / "out.xlsx"
            r = self.run_it(src, fbp, out)
            self.assertEqual(r.returncode, 0, r.stderr)
            ws = openpyxl.load_workbook(out)["Sheet1"]
            self.assertEqual([ws["A1"].value, ws["B1"].value, ws["C1"].value], ["x", "y", "=A1&B1"])
            self.assertIn("Feedback", ws["E1"].value)   # two empty columns after C
            self.assertIn("Score: 9 / 10", ws["E1"].value)
            texts = [c.value for row in ws["E1:G6"] for c in row if c.value]
            self.assertTrue(any(str(t).startswith("'=BAD()") for t in texts))  # never a live formula
            ws1 = openpyxl.load_workbook(out)["Sheet1"]
            self.assertEqual(ws1["C1"].fill.fgColor.rgb[-6:], "F4B183")  # cited cell coloured, value untouched
            self.assertIn("wrong range", ws1["C1"].comment.text)
            self.assertEqual(openpyxl.load_workbook(out)["Sheet2"]["A1"].value, "keep")
            self.assertTrue(any("Minor" in str(c.value) for row in openpyxl.load_workbook(out)["Sheet2"]["C1:E5"] for c in row))
            self.assertEqual(openpyxl.load_workbook(src)["Sheet1"].max_column, 3)  # original unchanged

    def test_tab_colours_follow_outcome(self):
        import openpyxl
        with tempfile.TemporaryDirectory() as tmp:
            src, fbp = self.make(tmp)
            fb = json.loads(fbp.read_text())
            fb["sheets"]["Sheet1"]["share"] = 0.5     # deduction -> red
            fb["sheets"]["Sheet2"]["share"] = 1       # warning only, no deduction -> yellow
            fbp.write_text(json.dumps(fb))
            out = Path(tmp) / "o.xlsx"
            self.assertEqual(self.run_it(src, fbp, out).returncode, 0)
            wb = openpyxl.load_workbook(out)
            self.assertEqual(wb["Sheet1"].sheet_properties.tabColor.rgb[-6:], "FF0000")
            self.assertEqual(wb["Sheet2"].sheet_properties.tabColor.rgb[-6:], "FFC000")
            fb["sheets"]["Sheet2"]["items"] = [{"type": "correct", "where": "A1", "text": "ok"}]
            fbp.write_text(json.dumps(fb))
            self.assertEqual(self.run_it(src, fbp, out).returncode, 0)
            self.assertIsNone(openpyxl.load_workbook(out)["Sheet2"].sheet_properties.tabColor)

    def test_every_visible_sheet_needs_feedback_and_content_preserved(self):
        import openpyxl
        with tempfile.TemporaryDirectory() as tmp:
            src, fbp = self.make(tmp)
            wb = openpyxl.load_workbook(src)
            wb["Sheet1"].merge_cells("A3:B3")
            wb["Sheet1"]["A3"] = "merged title"
            for i in range(5, 15):
                wb["Sheet1"].cell(i, 1, i)
                wb["Sheet1"].cell(i, 2, f"=A{i}*2")
            wb.save(src)
            out = Path(tmp) / "out.xlsx"
            self.assertEqual(self.run_it(src, fbp, out).returncode, 0)
            a, b = openpyxl.load_workbook(src), openpyxl.load_workbook(out)
            for name in a.sheetnames:
                for row in a[name].iter_rows():
                    for c in row:
                        if c.value is not None:
                            self.assertEqual(b[name][c.coordinate].value, c.value)
            self.assertIn("A3:B3", [str(m) for m in b["Sheet1"].merged_cells.ranges])
            fb = json.loads(fbp.read_text())
            del fb["sheets"]["Sheet2"]
            fbp.write_text(json.dumps(fb))
            r = self.run_it(src, fbp, Path(tmp) / "o3.xlsx")
            self.assertEqual(r.returncode, 1)
            self.assertIn("Sheet2", r.stderr)

    def test_refuses_same_file_and_unknown_sheet_and_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, fbp = self.make(tmp)
            self.assertEqual(self.run_it(src, fbp, src).returncode, 1)
            fb = json.loads(fbp.read_text())
            fb["sheets"]["Nope"] = {"items": []}
            fbp.write_text(json.dumps(fb))
            self.assertEqual(self.run_it(src, fbp, Path(tmp) / "o.xlsx").returncode, 1)
            csv = Path(tmp) / "a.csv"
            csv.write_text("a,b\n")
            self.assertEqual(self.run_it(csv, fbp, Path(tmp) / "o2.xlsx").returncode, 3)


class MacCompatibility(unittest.TestCase):
    """Checks that can run without a Mac: NFC/NFD names, Excel limits, temp folders behind symlinks, setup script."""

    def test_nfd_student_names_match_roster(self):
        import unicodedata
        d = data()
        d["students"][0]["name"] = unicodedata.normalize("NFD", d["students"][0]["name"] + "Şəkər Ğ")
        d["roster"][0] = unicodedata.normalize("NFC", d["students"][0]["name"])
        self.assertFalse(has(check(d), "Duplicate"))
        self.assertFalse(has(check(d), "Missing"))

    def test_sheet_name_rules(self):
        from build_report import sheet_name_problems
        self.assertEqual(sheet_name_problems(["Ümumi icmal", "Tələbə analizi"]), [])
        self.assertTrue(sheet_name_problems(["x" * 32]))
        self.assertTrue(sheet_name_problems(["a/b"]))
        self.assertTrue(sheet_name_problems(["A", "a"]))

    def test_build_report_nfc_and_quote_prefix(self):
        import unicodedata
        from openpyxl import load_workbook
        d = data()
        d["students"][0]["notes"] = unicodedata.normalize("NFD", "=cmd Şəkər")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "r.xlsx"
            from build_report import build
            build(d, str(out))
            wb = load_workbook(out)
            hit = [c for ws in wb.worksheets for row in ws.iter_rows() for c in row
                   if isinstance(c.value, str) and "Şəkər" in c.value]
            self.assertTrue(hit)
            self.assertTrue(all(c.value == unicodedata.normalize("NFC", c.value) for c in hit))
            self.assertTrue(all(c.quotePrefix for c in hit if c.value.startswith("=")))

    def test_workdir_behind_symlink(self):  # macOS: /var is a symlink to /private/var
        import workdir
        with tempfile.TemporaryDirectory() as tmp:
            real = Path(tmp) / "private"
            real.mkdir()
            link = Path(tmp) / "var"
            link.symlink_to(real, target_is_directory=True)
            made = Path(tempfile.mkdtemp(prefix="review_", dir=link))
            (made / workdir.MARKER).write_text("x")
            self.assertEqual(workdir.clean(made), "")
            self.assertFalse(made.exists())

    def test_live_link_slug_keeps_azerbaijani_letters(self):
        from live_link import slug
        self.assertEqual(slug("Əlaqə şöbəsi"), "Elaqesobesi")

    def test_setup_live_sh_runs_with_stubs(self):
        import shutil
        if not shutil.which("bash") or not shutil.which("openssl"):
            self.skipTest("bash/openssl missing")
        with tempfile.TemporaryDirectory() as tmp:
            home, stub = Path(tmp) / "home", Path(tmp) / "bin"
            home.mkdir()
            stub.mkdir()
            for name in ("python3", "pgrep"):  # python3 -m pip succeeds; no OBS is running
                f = stub / name
                f.write_text("#!/bin/sh\nexit " + ("1" if name == "pgrep" else "0") + "\n")
                f.chmod(0o755)
            env = dict(os.environ, HOME=str(home), PATH=f"{stub}:{os.environ['PATH']}")
            if sys.platform == "darwin":
                (home / "x").mkdir()
            r = subprocess.run(["bash", str(ROOT / "scripts" / "setup_live.sh")], env=env, capture_output=True, text=True)
            if sys.platform == "darwin":
                self.skipTest("needs OBS.app logic; run by hand on a Mac")
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            pw = (home / ".assignment-review" / "obs_password.txt").read_text()
            self.assertEqual(len(pw), 24)
            cfg = json.loads((home / ".config/obs-studio/plugin_config/obs-websocket/config.json").read_text())
            self.assertEqual(cfg["server_password"], pw)
            self.assertTrue((home / ".config/obs-studio/basic/scenes/Lesson.json").exists())


if __name__ == "__main__":
    unittest.main()
