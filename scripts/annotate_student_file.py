#!/usr/bin/env python3
"""Write the review feedback into a COPY of a student's Excel file.

Usage:
  python3 scripts/annotate_student_file.py student.xlsx feedback.json out.xlsx

feedback.json (all texts in the teacher's language):
{
  "labels": {"title": "...", "correct": "...", "warning": "...", "error": "...",
             "where": "...", "fix": "...", "score": "..."},
  "score_line": "Bal: 8.5 / 10",                       (optional)
  "sheets": {
    "Sheet name as in the student's file": {
      "summary": "One short sentence for this sheet",   (optional)
      "items": [{"type": "correct|warning|error", "where": "C12",
                 "text": "What is right or wrong and why", "fix": "Correct variant"}]
    }
  }
}

For every listed sheet a clearly designed note block is placed to the right of the student's
own data (two empty columns after the last used column), next to the task. Nothing in the
student's cells is changed. The original file is never overwritten.
Reads and writes only the given files; no network. Does not run macros.
Exit codes: 0 ok, 1 bad input, 3 file kind that cannot be annotated safely (charts, pivots,
images, .xls, .csv): give the feedback as a separate file instead.
"""
import json
import sys
import zipfile
import unicodedata
from pathlib import Path

from openpyxl import load_workbook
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


def annotate(src: Path, feedback: dict, out: Path) -> int:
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
    for name, spec in feedback.get("sheets", {}).items():
        for item in spec.get("items", []):
            if item.get("type") not in COLORS:
                print(f"Unknown item type on sheet {name}: {item.get('type')}", file=sys.stderr)
                return 1
        add_block(wb[name], spec, labels, feedback.get("score_line", "") if name == next(iter(feedback["sheets"])) else "")
    wb.save(out)
    return 0


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 1
    try:
        feedback = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        return annotate(Path(sys.argv[1]), feedback, Path(sys.argv[3]))
    except (OSError, json.JSONDecodeError, zipfile.BadZipFile, KeyError) as err:
        print(f"Cannot annotate: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
