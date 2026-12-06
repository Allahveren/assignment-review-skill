#!/usr/bin/env python3
"""Build the 3-sheet Excel report from a results file.

Usage: python3 scripts/build_report.py results.json report.xlsx

Reads the results file, writes only the given .xlsx path, uses no network.
Runs the final check first and refuses to build if it fails. Sheet names, headers
and status words come from "labels" in the results file (the teacher's language).
Group figures (counts, average, highest, lowest) are computed here, never typed in.
Requires: openpyxl (pip install openpyxl).
"""
import json
import sys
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
    header_row(ws, 4, titles)
    ws.freeze_panes = "A5"
    for s in data["students"]:
        susp = s.get("suspicion") or {}
        evidence = "; ".join(susp.get("evidence", []))
        if susp.get("similar_to"):
            evidence = (evidence + "; " if evidence else "") + L["similar_to"] + ": " + ", ".join(susp["similar_to"])
        row = [s["name"], s.get("score"), s.get("correct", 0), s.get("warning", 0), s.get("error", 0),
               status_text(L, s), L["level_" + susp["level"]] if susp.get("level") else "", evidence,
               s.get("notes", ""), s.get("feedback", "")]
        if has_label:
            row.append(s.get("grade_label", ""))
        ws.append(row)
    group = data.get("group", {})
    for title_key, items in (("weak_topics", group.get("weak_topics") or data.get("points_to_watch", [])),
                             ("next_lesson", group.get("next_lesson", []))):
        ws.append([])
        ws.append([L[title_key]])
        ws.cell(ws.max_row, 1).font = Font(bold=True)
        for line in items:
            ws.append([line])
    widths(ws, [24, 12, 10, 10, 10, 26, 12, 40, 36, 50, 10])

    # Report sheet 2: errors and warnings
    ws = wb.create_sheet(L["sheet_errors"])
    header_row(ws, 1, [L["student"], L["task"], L["where"], L["what"], L["comment"], L["correct_version"], L["type"], L["link"]])
    ws.freeze_panes = "A2"
    for s in data["students"]:
        for i in s.get("issues", []):
            comment = i.get("comment", "")
            if i.get("requirement"):
                comment = f"{i['requirement']}. {comment}" if comment else i["requirement"]
            ws.append([s["name"], i.get("task", ""), i.get("where", ""), i.get("what", ""), comment,
                       i.get("correct_version", ""), L[i["type"]], i.get("link", "")])
            ws.cell(ws.max_row, 7).fill = PatternFill("solid", fgColor=FILLS[i["type"]])
    widths(ws, [24, 12, 18, 36, 50, 36, 12, 30])

    # Report sheet 3: student analysis
    ws = wb.create_sheet(L["sheet_analysis"])
    header_row(ws, 1, [L["student"], L["scores_by_session"], L["strong_topics"], L["weak_topics_col"],
                       L["recurring"], L["trend"], L["recommendation"], L["academic_warning"], L["submission_warning"]])
    ws.freeze_panes = "A2"
    for s in data["students"]:
        a = s.get("analysis", {})
        trend = a.get("trend", "") if a.get("sessions_available", 0) >= 2 else L["insufficient_history"]
        ws.append([s["name"], a.get("history", ""), a.get("strong", ""), a.get("weak", ""), a.get("recurring", ""),
                   trend, a.get("recommendation", ""), a.get("academic_warning", ""), a.get("submission_warning", "")])
    widths(ws, [24, 22, 26, 26, 30, 22, 36, 30, 30])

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
    except KeyError as err:
        print(f"Missing label or field in results file: {err}", file=sys.stderr)
        return 2
    print(f"Report saved to {sys.argv[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
