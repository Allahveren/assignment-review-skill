# macOS notes

The skill is meant to work on Windows and macOS. This page lists what differs and what is checked.

## Install on a Mac
- Python 3: `xcode-select --install` (Apple's Command Line Tools, Python 3.9) or `brew install python`. The scripts need Python 3.7 or newer.
- Packages: `python3 -m pip install --user openpyxl`. If macOS answers "externally-managed-environment" (Homebrew Python), use a virtual environment: `python3 -m venv ~/.assignment-review/venv` and then `~/.assignment-review/venv/bin/python -m pip install openpyxl`. Run the scripts with that python.
- On Windows the command is `python` (or `py`); `python3` there is often only a Microsoft Store stub. On macOS use `python3`.
- Live lessons: `bash scripts/setup_live.sh` (see `references/live-lesson.md`). OBS and Jitsi both support macOS, including Apple Silicon; OBS's macOS Audio Capture source (student voices) needs OBS 30+ and macOS 13+, otherwise BlackHole.
- Permissions: OBS needs Screen Recording and Microphone in System Settings > Privacy & Security; restart OBS after granting. A browser or the Jitsi app that shares the screen needs Screen Recording too.

## Files and names
- macOS can give file names in decomposed form (NFD: `ş` as `s` + a combining mark). The scripts compare student names and sheet names in NFC, and the report is written in NFC, so Azerbaijani names match whatever system made them.
- Use `/` or `pathlib` only; no script uses `%APPDATA%`. Config goes to `~/.assignment-review/` on both systems; OBS settings go to `~/Library/Application Support/obs-studio` on macOS.
- `/var/folders/...` (temp folder) is a symlink on macOS; `workdir.py` resolves it, tested with a symlinked temp folder.
- `.gitattributes` keeps `.sh` files on LF (a CRLF script fails on a Mac with `bad interpreter`).

## Excel on a Mac
- The report is plain `.xlsx` written by openpyxl: no macros, formulas, comments or data validation, standard fonts (Calibri). Sheet names are checked before saving (1-31 characters, none of `[ ] : * ? /`, no duplicates), because Excel for Mac refuses to open a file that breaks these rules.
- Feedback copies of student files (`annotate_student_file.py`) refuse files with charts, images, pivots or notes instead of silently dropping them.
- MIME type for Drive upload/download: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`. If a student file arrives as a Google Sheet, export it to this type first.
- Menus and shortcuts differ on a Mac (Cmd instead of Ctrl, F4 is Cmd+T); a task written with Windows-only steps should be mentioned to the teacher.

## Status
Checked without a Mac: `bash -n`, shellcheck, the unit tests (also a run of `setup_live.sh` with stubs on Linux), Python version floor (vermin), LibreOffice opens the report. Needs a real Mac: OBS install and scene, permission prompts, audio capture, Jitsi with OBS, YouTube login, opening the report and a feedback copy in Excel for Mac.
