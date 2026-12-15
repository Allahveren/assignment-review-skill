#!/usr/bin/env python3
"""Build the Excel report (2 sheets; 3 with "errors_sheet": true) from a results file.

Usage: python3 scripts/build_report.py results.json report.xlsx

Reads the results file, writes only the given .xlsx path, uses no network.
Runs the final check first and refuses to build if it fails. Sheet names, headers
and status words come from "labels" in the results file (the teacher's language).
Group figures (counts, average, highest, lowest) are computed here, never typed in.
Requires: openpyxl (pip install openpyxl).
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_report import UNGRADED, check  # noqa: E402

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
except ImportError:
    print("openpyxl is missing. Install it with: pip install openpyxl", file=sys.stderr)
    sys.exit(2)

HEAD_FILL = PatternFill("solid", fgColor="1F3A5F")
HEAD_FONT = Font(bold=True, color="FFFFFF")
FILLS = {"error": "FCE4E4", "warning": "FFF3D6"}


FORMULA_START = ("=", "+", "-", "@", "\t", "\r", "\n")


def neutralize(wb) -> int:
    """Formula-injection guard. Student-origin text (answers, file names, notes) must never run as a formula.
    Every string cell is forced to text type, and text that starts with = + - @ tab CR LF also gets Excel's
    quote prefix (the cell shows the text unchanged; Excel will not evaluate it even if the cell is edited).
    Returns the number of cells that had a risky start."""
    risky = 0
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str):
                    c.value = unicodedata.normalize("NFC", c.value)  # one spelling of ş, ç, ğ, ö, ü, İ whatever the source OS
                    c.data_type = "s"
                    if c.value.startswith(FORMULA_START):
                        c.quotePrefix = True
                        risky += 1
    return risky


def sheet_name_problems(names) -> list:
    """Excel (Windows and Mac) refuses to open a workbook whose sheet names break these rules."""
    problems, seen = [], set()
    for n in names:
        if not n or len(n) > 31:
            problems.append(f"sheet name must be 1-31 characters: {n!r}")
        if re.search(r"[\[\]:*?/\\]", n) or n.startswith("'") or n.endswith("'"):
            problems.append(f"sheet name has a forbidden character ([ ] : * ? / \\ or a quote at the ends): {n!r}")
        if n.lower() in seen:
            problems.append(f"sheet names must differ (case ignored): {n!r}")
        seen.add(n.lower())
    return problems


def header_row(ws, row, titles):
    for col, t in enumerate(titles, start=1):
        c = ws.cell(row, col, t)
        c.fill, c.font = HEAD_FILL, HEAD_FONT
        c.alignment = Alignment(vertical="center", wrap_text=True)


def widths(ws, sizes):
    for i, w in enumerate(sizes, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def status_text(L, s):
    key = "submitted" if s["status"] == "checked" else s["status"]
    text = L["status_" + key]
    return f"{text} ({s['late_by']})" if s.get("late_by") else text


def penalty_text(L, r):
    """Visible late-penalty note, e.g. "Late penalty: -1 (late by 30 h)". Empty when nothing was deducted."""
    pen = r.get("late_penalty") or 0
    if not pen:
        return ""
    return L["late_penalty_note"].format(points=f"{pen:g}", delay=r.get("late_by", ""))


def mentor_note(L, s):
    """Short data only (score, late note). Students who did not submit get the plain "not submitted" label."""
    if s["status"] == "not_submitted":
        return L["status_not_submitted"]
    return "\n".join(x for x in (s.get("notes", ""), penalty_text(L, s)) if x)


def late_list(L, data, name):
    """Late submissions of one student across sessions, for the analysis sheet."""
    out = []
    for r in data["students"] + data.get("earlier_sessions", []):
        if r["name"] == name and r["status"] == "late":
            out.append(f"{r.get('session') or data.get('session', '')}: {r['late_by']}".strip(": "))
    return "; ".join(out)


def group_figures(data):
    st = data["students"]
    graded = [s for s in st if s["status"] not in UNGRADED and s.get("score") is not None]
    scores = [s["score"] for s in graded]
    submitted = sum(1 for s in st if s["status"] in ("submitted", "checked", "late"))
    missing = sum(1 for s in st if s["status"] == "not_submitted")
    avg = round(sum(scores) / len(scores), 2) if scores else ""
    return [len(st), submitted, missing, avg, max(scores) if scores else "", min(scores) if scores else ""]


def build(data: dict, out: str) -> None:
    L = data["labels"]
    names = [L["sheet_summary"], L["sheet_analysis"]] + ([L["sheet_errors"]] if data.get("errors_sheet") else [])
    bad = sheet_name_problems(names)
    if bad:
        raise ValueError("; ".join(bad))
    wb = Workbook()

    # Report sheet 1: overall summary
    ws = wb.active
    ws.title = L["sheet_summary"]
    fig_titles = [L["total_students"], L["submitted_count"], L["missing_count"], L["average"], L["highest"], L["lowest"]]
    header_row(ws, 1, fig_titles)
    for col, v in enumerate(group_figures(data), start=1):
        ws.cell(2, col, v)
    has_label = any(s.get("grade_label") for s in data["students"])
    titles = [L["student"], L["score"], L["correct"], L["warning"], L["error"], L["status"],
              L["suspicion"], L["suspicion_evidence"], L["notes"], L["feedback"]]
    if has_label:
        titles.append(L.get("grade_label", "Grade"))
    has_pen = any(s.get("late_penalty") for s in data["students"])
    if has_pen:
        titles.append(L["late_penalty"])
    header_row(ws, 4, titles)
    ws.freeze_panes = "A5"
    for s in data["students"]:
        susp = s.get("suspicion") or {}
        evidence = "; ".join(susp.get("evidence", []))
        if susp.get("similar_to"):
            evidence = (evidence + "; " if evidence else "") + L["similar_to"] + ": " + ", ".join(susp["similar_to"])
        row = [s["name"], s.get("score"), s.get("correct", 0), s.get("warning", 0), s.get("error", 0),
               status_text(L, s), L["level_" + susp["level"]] if susp.get("level") else "", evidence,
               mentor_note(L, s), s.get("feedback") or (L["status_not_submitted"] if s["status"] == "not_submitted" else "")]
        if has_label:
            row.append(s.get("grade_label", ""))
        if has_pen:
            row.append(penalty_text(L, s))
        ws.append(row)
    earlier = data.get("earlier_sessions", [])
    if earlier:
        ws.append([])
        ws.append([L["earlier_sessions"]])
        ws.cell(ws.max_row, 1).font = Font(bold=True)
        header_row(ws, ws.max_row + 1, [L["student"], L["session"], L["submitted_delay"], L["score"], L["late_penalty"],
                                    L["correct"], L["warning"], L["error"], L["notes"]])
        for e in earlier:
            if e["status"] in ("submitted", "checked", "late"):
                when = " ".join(x for x in (e.get("submitted_at", ""), f"({e['late_by']})" if e.get("late_by") else "") if x)
            else:
                when = L["status_" + e["status"]]
            ws.append([e["name"], e["session"], when, e.get("score"), penalty_text(L, e), e.get("correct", 0),
                       e.get("warning", 0), e.get("error", 0),
                       "\n".join(x for x in (e.get("notes", ""), penalty_text(L, e)) if x)])
            for c in ws[ws.max_row]:
                c.alignment = Alignment(vertical="top", wrap_text=True)
    group = data.get("group", {})
    for title_key, items in (("weak_topics", group.get("weak_topics") or data.get("points_to_watch", [])),
                             ("next_lesson", group.get("next_lesson", []))):
        ws.append([])
        ws.append([L[title_key]])
        ws.cell(ws.max_row, 1).font = Font(bold=True)
        for line in items:
            ws.append([line])
    widths(ws, [24, 12, 24, 12, 24, 26, 12, 40, 36, 50, 10, 24])

    # Report sheet 2: errors and warnings. Off by default: the per-item feedback is written into each student's own file
    # (scripts/annotate_student_file.py). Set "errors_sheet": true in the results file to add it.
    if data.get("errors_sheet"):
        ws = wb.create_sheet(L["sheet_errors"])
        header_row(ws, 1, [L["student"], L["session"], L["task"], L["where"], L["what"], L["comment"], L["correct_version"], L["type"], L["link"]])
        ws.freeze_panes = "A2"
        for s in data["students"] + earlier:
            for i in s.get("issues", []):
                comment = i.get("comment", "")
                if i.get("requirement"):
                    comment = f"{i['requirement']}. {comment}" if comment else i["requirement"]
                ws.append([s["name"], s.get("session") or data.get("session", ""), i.get("task", ""), i.get("where", ""), i.get("what", ""), comment,
                           i.get("correct_version", ""), L[i["type"]], i.get("link", "")])
                ws.cell(ws.max_row, 8).fill = PatternFill("solid", fgColor=FILLS[i["type"]])
        widths(ws, [24, 14, 12, 18, 36, 50, 36, 12, 30])

    # Report sheet 3: student analysis
    ws = wb.create_sheet(L["sheet_analysis"])
    header_row(ws, 1, [L["student"], L["scores_by_session"], L["strong_topics"], L["weak_topics_col"],
                       L["recurring"], L["trend"], L["recommendation"], L["academic_warning"], L["submission_warning"], L["late_submissions"]])
    ws.freeze_panes = "A2"
    for s in data["students"]:
        a = s.get("analysis", {})
        trend = a.get("trend", "") if a.get("sessions_available", 0) >= 2 else L["insufficient_history"]
        ws.append([s["name"], a.get("history", ""), a.get("strong", ""), a.get("weak", ""), a.get("recurring", ""),
                   trend, a.get("recommendation", ""), a.get("academic_warning", ""), a.get("submission_warning", ""), late_list(L, data, s["name"])])
    widths(ws, [24, 22, 26, 26, 30, 22, 36, 30, 30, 30])

    neutralize(wb)
    wb.save(out)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as err:
        print(f"Cannot read {sys.argv[1]}: {err}", file=sys.stderr)
        return 2
    problems = check(data)
    if problems:
        for p in problems:
            print("PROBLEM:", p)
        print("Report not built. Fix the problems first.")
        return 1
    try:
        build(data, sys.argv[2])
    except ValueError as err:
        print(f"Report not built: {err}", file=sys.stderr)
        return 1
    except KeyError as err:
        print(f"Missing label or field in results file: {err}", file=sys.stderr)
        return 2
    print(f"Report saved to {sys.argv[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
