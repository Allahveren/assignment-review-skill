#!/usr/bin/env python3
"""Temporary work folder for one review (downloads and intermediate files).

Usage:
  python3 scripts/workdir.py new            # prints the path of a new temporary folder
  python3 scripts/workdir.py clean <folder> # deletes it (only folders made by "new")

"new" creates a folder in the system temp directory with a marker file.
"clean" refuses any folder without that marker, and refuses a folder that contains
the current directory, so it cannot delete the report folder or anything else.
Uses no network.
"""
import shutil
import sys
import tempfile
from pathlib import Path

MARKER = ".review_workdir"


def new() -> Path:
    path = Path(tempfile.mkdtemp(prefix="review_"))
    (path / MARKER).write_text("temporary review folder\n", encoding="utf-8")
    return path


def clean(folder) -> str:
    """Delete a folder made by new(). Returns "" on success, otherwise the reason."""
    path = Path(folder).resolve()
    if not (path / MARKER).is_file():
        return "not a review work folder (marker missing); nothing deleted"
    cwd = Path.cwd().resolve()
    if path == cwd or path in cwd.parents:
        return "the current directory is inside this folder; nothing deleted"
    try:
        shutil.rmtree(path)
    except OSError as err:
        return f"could not delete: {err}"
    return ""


def main() -> int:
    args = sys.argv[1:]
    if args == ["new"]:
        print(new())
        return 0
    if len(args) == 2 and args[0] == "clean":
        problem = clean(args[1])
        if problem:
            print(problem, file=sys.stderr)
            return 1
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
