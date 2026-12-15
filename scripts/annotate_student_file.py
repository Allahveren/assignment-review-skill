#!/usr/bin/env python3
"""Write the review feedback into a COPY of a student's Excel file.

Usage:
  python3 scripts/annotate_student_file.py student.xlsx feedback.json out.xlsx [--no-highlight]

feedback.json (all texts in the teacher's language):
{
  "labels": {"title": "...", "correct": "...", "warning": "...", "error": "...",
             "where": "...", "fix": "...", "score": "..."},
  "score_line": "Bal: 8.5 / 10",                       (optional)
  "sheets": {
    "Sheet name as in the student's file": {
      "share": 1,            (share earned for this sheet: 1, 0.5 or 0; decides the tab colour)
      "tab": "red|yellow|none",   (optional override of the tab colour)
      "summary": "One short sentence for this sheet",   (optional)
      "items": [{"type": "correct|warning|error", "where": "C12",
                 "text": "What is right or wrong and why", "fix": "Correct variant"}]
    }
  }
}

The output is the STUDENT'S OWN WORKBOOK (same sheets, answers, formulas, layout) with feedback
added beside the work. Never build a new workbook for the feedback. On every visible sheet a
colored note block is placed to the right of the student's data (two empty columns after the last
used column); every sheet must be listed in the feedback file, otherwise the script stops.
Each cell named in "where" gets a matching colored fill (red/amber/green) and a cell note, unless
--no-highlight is given.
The sheet tab is coloured by outcome: red if points were deducted on that sheet (share below 1), yellow if there are
warnings/errors but no deduction (share 1), no colour if the sheet is fully correct. After saving, the script re-reads both files and fails (and deletes the
output) if any original cell value, formula or merged range differs. The original is never overwritten.
Reads and writes only the given files; no network. Does not run macros.
Exit codes: 0 ok, 1 bad input, 3 file kind that cannot be annotated safely (charts, pivots,
images, .xls, .csv): give the feedback as a separate file instead.
"""
import json
import re
import sys
import zipfile
import unicodedata
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

COLORS = {"correct": ("E2F0D9", "375623"), "warning": ("FFF2CC", "7F6000"), "error": ("F8D7DA", "842029")}
HEADER_FILL = "1F3864"
UNSAFE_PARTS = ("xl/charts/", "xl/pivotTables/", "xl/drawings/", "xl/media/", "xl/slicers/")
BLOCK_COLS = 3          # status | where | text and fix
WIDTHS = (14, 12, 60)
THIN = Side(style="thin", color="BFBFBF")


def plain(text) -> str:
    """Student-visible text is always plain text, never a formula."""
    t = "" if text is None else str(text)
    return "'" + t if t[:1] in ("=", "+", "-", "@") else t


def check_file(path: Path) -> str:
    if path.suffix.lower() not in (".xlsx", ".xlsm"):
        return f"{path.suffix or 'this file kind'} cannot be annotated in place."
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if name.startswith(UNSAFE_PARTS):
                return f"The file contains {name.split('/')[1]} that would be lost when saving."
    return ""


def rows_needed(text: str, width_chars: int) -> int:
    return max(1, sum(-(-max(len(line), 1) // width_chars) for line in str(text).split("\n")))


def add_block(ws, spec: dict, labels: dict, score_line: str = "") -> None:
    col0 = ws.max_column + 2
    start = 1
    for i, w in enumerate(WIDTHS):
        ws.column_dimensions[get_column_letter(col0 + i)].width = w
    last = col0 + BLOCK_COLS - 1

    def merged(row, text, font, fill=None, height=None):
        ws.merge_cells(start_row=row, start_column=col0, end_row=row, end_column=last)
        c = ws.cell(row, col0, plain(text))
        c.font = font
        c.alignment = Alignment(wrap_text=True, vertical="center", indent=1)
        if fill:
            for k in range(col0, last + 1):
                ws.cell(row, k).fill = PatternFill("solid", fgColor=fill)
        if height:
            ws.row_dimensions[row].height = height

    row = start
    merged(row, labels["title"] + (f"   |   {score_line}" if score_line else ""),
           Font(bold=True, size=12, color="FFFFFF"), HEADER_FILL, 24)
    row += 1
    if spec.get("summary"):
        merged(row, spec["summary"], Font(italic=True, size=10, color="404040"), "F2F2F2",
               max(18, 15 * rows_needed(spec["summary"], 85)))
        row += 1
    for item in spec.get("items", []):
        kind = item["type"]
        fill, ink = COLORS[kind]
        body = item.get("text", "")
        if item.get("fix"):
            body += f"\n{labels['fix']}: {item['fix']}"
        cells = ((labels[kind], Font(bold=True, color=ink)),
                 (item.get("where", ""), Font(color=ink)),
                 (body, Font(color="000000")))
        for k, (val, font) in enumerate(cells):
            c = ws.cell(row, col0 + k, plain(val))
            c.font = font
            c.fill = PatternFill("solid", fgColor=fill)
            c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")
            c.border = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
        ws.row_dimensions[row].height = max(ws.row_dimensions[row].height or 15, 15 * rows_needed(body, 62))
        row += 1


CELL_RE = re.compile(r"^\$?([A-Z]{1,3})\$?(\d{1,7})$")
STRONG = {"correct": "A9D18E", "warning": "FFD966", "error": "F4B183"}
RANK = {"correct": 0, "warning": 1, "error": 2}


def highlight(ws, spec: dict, labels: dict) -> None:
    """Colour the cells named in 'where' (single cells or ranges) and attach a short note. Values stay untouched."""
    worst = {}
    for item in spec.get("items", []):
        for part in re.split(r"[;,\s]+", str(item.get("where", "")).replace("\u2013", ":")):
            part = part.split("!")[-1]
            ends = part.split(":")
            if not all(CELL_RE.match(e) for e in ends) or len(ends) > 2:
                continue
            try:
                got = ws[part.replace("$", "")]
                cells = [got] if not isinstance(got, tuple) else [c for row in got for c in (row if isinstance(row, tuple) else (row,))]
            except ValueError:
                continue
            if len(cells) > 60:
                continue
            for c in cells:
                if RANK[item["type"]] >= worst.get(c.coordinate, (-1,))[0]:
                    worst[c.coordinate] = (RANK[item["type"]], item)
    for coord, (_, item) in worst.items():
        c = ws[coord]
        c.fill = PatternFill("solid", fgColor=STRONG[item["type"]])
        note = f"{labels[item['type']]}: {item.get('text', '')}"
        if item.get("fix"):
            note += f"\n{labels['fix']}: {item['fix']}"
        if c.comment is None:
            c.comment = Comment(plain(note), labels["title"], width=320, height=120)


TAB = {"red": "FF0000", "yellow": "FFC000"}


def tab_color(spec: dict) -> str:
    """red = points deducted, yellow = findings without deduction, none = fully correct."""
    if spec.get("tab") in ("red", "yellow", "none"):
        return spec["tab"]
    findings = [i for i in spec.get("items", []) if i.get("type") in ("warning", "error")]
    if "share" in spec:
        if spec["share"] < 1:
            return "red"
        return "yellow" if findings else "none"
    if any(i["type"] == "error" for i in findings):
        return "red"
    return "yellow" if findings else "none"


def verify_preserved(src: Path, out: Path) -> list:
    """Every original cell (value or formula), merged range and sheet must still be in the output."""
    problems = []
    a = load_workbook(src, keep_vba=src.suffix.lower() == ".xlsm")
    b = load_workbook(out, keep_vba=src.suffix.lower() == ".xlsm")
    for name in a.sheetnames:
        if name not in b.sheetnames:
            problems.append(f"Sheet missing in output: {name}")
            continue
        wa, wb_ = a[name], b[name]
        for row in wa.iter_rows():
            for c in row:
                if c.value is not None and wb_[c.coordinate].value != c.value:
                    problems.append(f"{name}!{c.coordinate} changed")
        if {str(m) for m in wa.merged_cells.ranges} - {str(m) for m in wb_.merged_cells.ranges}:
            problems.append(f"{name}: merged ranges changed")
    return problems


def annotate(src: Path, feedback: dict, out: Path, do_highlight: bool = True) -> int:
    problem = check_file(src)
    if problem:
        print(problem, "Give the feedback as a separate file.", file=sys.stderr)
        return 3
    labels = feedback["labels"]
    for key in ("title", "correct", "warning", "error", "fix"):
        if key not in labels:
            print(f"Missing label: {key}", file=sys.stderr)
            return 1
    if out.resolve() == src.resolve():
        print("The output must be a different file than the student's original.", file=sys.stderr)
        return 1
    wb = load_workbook(src, keep_vba=src.suffix.lower() == ".xlsm")
    # Match sheet names by their NFC form: macOS can hand over NFD text (ş = s + combining cedilla) for the same name.
    real = {unicodedata.normalize("NFC", n): n for n in wb.sheetnames}
    feedback["sheets"] = {real.get(unicodedata.normalize("NFC", n), n): spec for n, spec in feedback.get("sheets", {}).items()}
    missing = [n for n in feedback.get("sheets", {}) if n not in wb.sheetnames]
    if missing:
        print("Sheets not found in the student's file: " + ", ".join(missing), file=sys.stderr)
        return 1
    uncovered = [n for n in wb.sheetnames if wb[n].sheet_state == "visible" and n not in feedback.get("sheets", {})]
    if uncovered:
        print("Every visible sheet needs a feedback block. Missing: " + ", ".join(uncovered), file=sys.stderr)
        return 1
    for name, spec in feedback.get("sheets", {}).items():
        for item in spec.get("items", []):
            if item.get("type") not in COLORS:
                print(f"Unknown item type on sheet {name}: {item.get('type')}", file=sys.stderr)
                return 1
        color = tab_color(spec)
        if color != "none":
            wb[name].sheet_properties.tabColor = TAB[color]
        if do_highlight:
            highlight(wb[name], spec, labels)
        add_block(wb[name], spec, labels, feedback.get("score_line", "") if name == next(iter(feedback["sheets"])) else "")
    wb.save(out)
    problems = verify_preserved(src, out)
    if problems:
        out.unlink(missing_ok=True)
        print("The student's content was not preserved, output deleted: " + "; ".join(problems[:10]), file=sys.stderr)
        return 1
    return 0


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--no-highlight"]
    if len(args) != 3:
        print(__doc__)
        return 1
    try:
        feedback = json.loads(Path(args[1]).read_text(encoding="utf-8"))
        return annotate(Path(args[0]), feedback, Path(args[2]), "--no-highlight" not in sys.argv)
    except (OSError, json.JSONDecodeError, zipfile.BadZipFile, KeyError) as err:
        print(f"Cannot annotate: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
