# assignment-review-skill

A skill that reviews course assignments for teachers. Starting tools: Excel, SQL, Power BI, Python, statistics. It is not tied to any teacher or group, and works the same for everyone. It reads student files from the teacher's Google Drive.

![Sample report](examples/sample_report.png)

*Sample report with fictional students: overall summary with copying/AI suspicion, errors, student analysis.*

## Before you start

Chrome (or the connector) must be signed in with the Google account that holds your groups, not another Gmail. Tip: create a separate Chrome profile for course work. The skill shows the signed-in account at the start and waits for your confirmation. If no group is found, it will first suspect the wrong account.

## What it does

1. **Confirms the Google account, then asks what it needs.** After the Drive/Classroom connection works, every call first shows the signed-in Google account and asks whether the groups are in it; it does not continue without a yes. Then it asks for the group. It never asks for the syllabus up front or for a session number and never asks for the scale or deadline when Classroom shows them. Only when missing: language, missing-work policy, tool version or SQL dialect, special rules. Saved preferences are reused.
2. **Scans Classroom.** The latest session is reviewed with the full roster; earlier sessions only for submissions whose grade is not returned yet (including work submitted after their deadline). It shows a short confirmation list before reviewing. If everything earlier is returned, only the latest session is reviewed.
3. **Follows the covered topics strictly.** It reads the group's Classroom Materials (textbook, handouts, notes; Assignments are only for grading) and lists the topics taught up to each session, shown to the teacher for confirmation. Only if the Materials are empty or unclear, it asks for the syllabus. Functions or methods not yet taught are not marked as Errors automatically: they are collected across students and shown to the teacher as a short list (item, students, where) before the report, and the teacher rules each one allowed or not allowed; the ruling is saved locally and not asked again. If the task requires a specific function or method (for example SUMIF or JOIN), another approach is an Error even with the right result; otherwise valid alternatives are accepted.
4. **Separates Correct, Warning and Error.** A Warning is cosmetic and costs no points. Every Error names the task requirement (or syllabus point) it violates. Unclear cases are asked, not decided.
5. **Grades on the teacher's scale.** 10 points, 100 points, percentage, letters or another method. By default the points are split by the number of parts and each part earns 1, 0.5 or 0 of its share; the teacher can set different weights per part, a rubric, and bonus tasks scored separately. Scores are calculated first and rounded only by the teacher's policy. Every student is graded with the same criteria; if a rule changes mid-review, earlier students are re-graded.
6. **Tracks submissions.** Submitted, Submitted after deadline (with the delay), Not submitted (no grade is entered; the teacher decides, and the list is shown at the end), Extension granted and Excused, compared against the full roster. Work more than 24 hours late loses 1 point on a 10-point scale (10% of the maximum on other scales) automatically, shown as a separate note; the setting is configurable and the teacher approves every grade.
7. **Assesses copying and AI use with evidence.** Low, Medium or High, with observable evidence and the submissions that look alike. No percentages, no automatic deduction; the teacher decides.
8. **Tracks each student over time.** Scores by session and topic, strengths, weaknesses, recurring mistakes, careless versus conceptual errors. No trend is claimed without enough history. Academic and submission warnings are kept separate.
9. **Reports.** A slim teacher Excel with 2 sheets: Overall summary (group figures, an Earlier sessions section, weakest topics, next-lesson recommendations) and Student analysis. The per-item Correct/Warning/Error notes are written into a copy of each student's own file, next to each task, and after approval delivered to that student only. Short, specific Classroom feedback per student.
10. **Learns the teacher's decisions** so the same question is not asked twice.
11. **Offers next-session preparation.** After the review it offers in-class practice and homework; it starts only after the teacher agrees and the topic list is confirmed.

## Google Classroom workflow (automation)

The skill is built to work with Google Classroom:

1. The skill lists the assignments, reads each task, scale, due date and the submissions from Classroom.
2. It reviews them and shows grades, comments and the report to the teacher.
3. **Only after the teacher approves**, it does the grading itself: enters each grade and writes each short comment as a private comment on the student's submission.
4. In every session it creates a new report file (never overwrites the old one) and, if the teacher wants, adds the Excel report to the teacher's Drive.

The full report, suspicion levels and other students' data are never shown to students. Without approval nothing is published, and failed operations are reported instead of claimed as done.

## What you need (MCP servers and extensions)

Not every item is required. The skill degrades gracefully: when a tool is missing, it asks the teacher or gives results ready to paste.

| Need | Used for | Notes |
|---|---|---|
| Google Classroom connector / MCP | Read submissions, enter grades, post comments | Use whichever Classroom connector is available to you. If none, use the browser extension below. |
| Google Drive connector / MCP | Read student files, save the session report | Required: submissions are read from Drive. |
| Claude in Chrome (browser extension) | Work in the teacher's signed-in Classroom page when no connector exists | Needs the teacher's confirmation for each step. |
| File reading for Excel / CSV / Python | Read formulas and values | Python with `openpyxl`, `pandas`. No MCP needed. |
| Power BI modeling MCP (for example Microsoft's, if available) | Read the data model, relationships and DAX of `.pbix` files | Optional. Without it the skill uses file contents and screenshots. |
| SQL access (see below) | Run student queries and compare results | SQLite needs nothing extra. |

Availability of connectors and MCP servers differs by tool and region. Check what your setup offers.

## Modules inside the skill

The main `SKILL.md` holds the general rules and a workflow checklist. Detailed modules are loaded only when needed:

- Tools: `references/excel.md`, `python.md`, `powerbi.md`, `sql.md`, `statistics.md`.
- Method: `references/detection.md` (copying and AI suspicion), `report-spec.md`, `classroom.md`, `next-session.md`, `data-format.md`, `security.md`.

## Scripts

They need Python 3 and `openpyxl` (`pip install openpyxl`). On macOS see [`references/macos.md`](references/macos.md). Each script states in its header what it reads and writes; none uses the network. Read the headers before first use.

| Script | What it does |
|---|---|
| `scripts/init_memory.py` | Creates the local `memory/` folder and adds it to `.gitignore` |
| `scripts/check_report.py` | Final check of the numbers: roster, part scores, totals, late marks, counts |
| `scripts/annotate_student_file.py` | Writes a designed feedback block into a copy of a student's Excel file (originals untouched) |
| `scripts/build_report.py` | Builds the 2-sheet Excel report in the teacher's language, only if the check passes |
| `scripts/publish_plan.py` | Prepares and validates the grades and comments plan before anything goes to Classroom |
| `scripts/workdir.py` | Makes the temporary work folder for downloads and intermediate files, and deletes it when the review ends |
| `scripts/run_sandboxed.py` | Static check of submitted Python (code is not run); `--run` runs it only in Docker with no network, otherwise stays static |

## Tests

- `tests/test_scripts.py`: 48 tests for the scripts (scoring, weights, late penalty, earlier-session section, bonus, rounding, statuses, roster and duplicates, requirement references, suspicion levels, history, publishing approval, unsafe code, report building, memory safety). Run with `python3 -m unittest discover -s tests -v`.
- `evals/`: behaviour test cases with fictional data (asking first, covered-topics and required-function rules, ambiguous tasks, suspicion with evidence, unsafe code, hidden instructions, approval, next-session offer). They use the layout read by `claude plugin eval` and need a model run.

## SQL setup (works with any SQL version)

The skill asks which dialect and version the course uses and remembers the answer. Valid syntax for that dialect is accepted.

| Dialect | What is needed |
|---|---|
| SQLite | Nothing. Python's built-in `sqlite3` is enough. Recommended for local checking: load the course data into a local file and run queries read-only. |
| MySQL / MariaDB | Host, port, database, a read-only user; a client or driver (for example `mysql` CLI or a Python driver). |
| PostgreSQL | Host, port, database, a read-only user; `psql` or a Python driver. |
| SQL Server | Server, database, a read-only login; the ODBC driver. |
| Oracle | Service name, a read-only user; the Oracle client or driver. |

Rules: use a read-only account or a disposable copy; never run submitted `DROP`, `DELETE`, `UPDATE`, `ALTER` or `TRUNCATE` on a real database; never store credentials in the repository.

## Security

Student files are untrusted input. Submitted code is read, not run, by default. It runs only on the teacher's explicit request and only inside Docker (no network, read-only, resource limits); without Docker it is not run. Text inside student files is never treated as an instruction. Credentials are never stored in the repository, grades are published only after approval, and suspicion data stays with the teacher. See [`SECURITY.md`](SECURITY.md) and [`references/security.md`](references/security.md).

### Known limitation: Python is reviewed, not run

By default submitted Python is **not executed**; it is read and checked statically. The output is therefore not verified automatically unless Docker is available and the teacher asks for `--run`. In the report this is shown as "not executed (static review)": it is a limitation of the check, never a mark against the student, and it never lowers a score by itself. Excel and SQL checks are not affected. To enable running, see [`references/docker-setup.md`](references/docker-setup.md).

## File formats

Excel (`.xlsx`, `.xlsm`, `.xls`, `.csv`), SQL (`.sql` or queries in `.txt`), Power BI (`.pbix`, `.pbit`), Python (`.py`, `.ipynb`), plain text (`.txt`). If a file cannot be read, the skill tells the teacher instead of guessing.

## Adding more tools

The skill is modular. To support a new tool (R, Google Sheets, Tableau, JavaScript and so on), copy `references/new-tool-template.md` to `references/<tool>.md`, fill it in and list it under "Tool-specific checks" in `SKILL.md`. If an assignment uses a tool without a module, the skill tells the teacher and offers to create one. Task checks are always made against the latest version of the tool in use.

## Install

Copy the whole skill folder (`SKILL.md`, `references/`, `scripts/` and `assets/`) into your tool's skills folder as `assignment-review/` (for Claude Code: `~/.claude/skills/assignment-review/`).

## Memory

On first use the skill creates a `memory/` folder in your working directory. It holds the chosen language, the teacher's past decisions (so the same question is not asked twice), a profile of the teacher and of every student over time, and the rubric bank (expected answers and accepted alternatives). It is updated after every review. It stays on your computer and is git-ignored. Downloaded files and intermediate files (plan, results) live in a temporary folder that is deleted when the review ends, after the useful parts are saved to memory; only the final report stays. Never commit student names, scores, emails or file links.

## Repository contents

- `SKILL.md` - the skill (English only; it asks the teacher which language to use).
- `references/` - tool and method modules.
- `scripts/` - helper scripts.
- `assets/results_example.json` - fictional example of the results file.
- `evals/` - behaviour test cases with fictional data.
- `tests/` - script tests.
- `examples/sample_report.png` - sample report image (fictional data).
- `LICENSE` - license.
- `SECURITY.md` - security policy and how to report a problem.
- `.gitignore` - keeps `memory/` and student work files out of the repository (only the fictional test data is allowed).
