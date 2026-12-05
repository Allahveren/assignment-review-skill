# assignment-review-skill

A skill that reviews course assignments for teachers. Starting tools: Excel, SQL, Power BI, Python, statistics. It is not tied to any teacher, group or Drive, and works the same for everyone.

![Sample report](examples/sample_report.png)

*Sample report with fictional students: overall summary with copying/AI suspicion, errors, student analysis.*

## What it does

1. **Asks first.** Language, grading method (10 points, 100 points, percentage, letters or another), which tool the assignment is in (and its version), group, task/session number, deadline and syllabus, before every review. It never assumes "the latest task" and never assumes a topic was covered.
2. **Builds the student list.** Submitted, submitted after the deadline (with the delay) and not submitted (score 0). Status words follow the report language.
3. **Grades.** On the teacher's own scale (10, 100, percentage, letters or another; asked at the first review and remembered), split by the number of parts (worksheets in Excel, questions in SQL, Python, Power BI), so 5, 10 or 20 parts all add up to the maximum; each part earns 1, 0.5 or 0 of its share and the total is rounded to a sensible step. Findings are sorted into Correct, Warning (no deduction) and Error. Alternative solutions that meet the task and use covered topics are accepted. Doubtful cases are asked, not decided.
4. **Checks copying and AI use.** Submissions are compared with each other and with the student's earlier work. Signals: identical mistakes, identical unusual solutions, file metadata, functions not yet covered, a solution that is too clean for the student's level. The result is a suspicion percentage with the reason and who the work resembles. It is never presented as fact and never lowers a score automatically. The teacher decides.
5. **Analyzes each student's trend.** Per student and per topic across sessions: improving, stable or declining, with strong and weak topics. Group-level hard topics are reported too.
6. **Early warning.** A student with 2 weak or missing sessions in a row is flagged in the report, so the teacher can step in early.
7. **Reports.** One Excel file with 3 sheets: Overall summary, Errors, Student analysis. Short feedback per student, with a practice recommendation for the weak topic.
8. **Prepares the next session.** Asks the next lesson's topic and how many practice exercises and homework tasks are needed, mixes earlier topics with the new ones, agrees the topic list with the teacher, then writes both in the teacher's style.

## Google Classroom workflow (automation)

The skill is built to work with Google Classroom:

1. The skill reads the assignment and the student submissions from Classroom.
2. It reviews them and shows grades, comments and the report to the teacher.
3. **Only after the teacher approves**, it does the grading itself: enters each grade and writes each short comment as a private comment on the student's submission.
4. In every session it creates a new report file (never overwrites the old one) and, if the teacher wants, adds the Excel report to the teacher's Drive.

The full report, suspicion percentages and other students' data are never shown to students. Without approval nothing is published.

## What you need (MCP servers and extensions)

Not every item is required. The skill degrades gracefully: when a tool is missing, it asks the teacher or gives results ready to paste.

| Need | Used for | Notes |
|---|---|---|
| Google Classroom connector / MCP | Read submissions, enter grades, post comments | Use whichever Classroom connector is available to you. If none, use the browser extension below. |
| Google Drive connector / MCP | Read student files, save the session report | Optional if files are available locally. |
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

Run them, do not read them. They need Python 3 and `openpyxl` (`pip install openpyxl`).

| Script | What it does |
|---|---|
| `scripts/init_memory.py` | Creates the local `memory/` folder and adds it to `.gitignore` |
| `scripts/check_report.py` | Final check of the numbers: roster, part scores, totals, late marks, counts |
| `scripts/build_report.py` | Builds the 3-sheet Excel report in the teacher's language, only if the check passes |
| `scripts/publish_plan.py` | Prepares and validates the grades and comments plan before anything goes to Classroom |
| `scripts/run_sandboxed.py` | Scans submitted Python for risky patterns, then runs it with time and memory limits and no network where possible |

## Tests

`evals/` holds test cases with fictional data: asking before grading, flagging an uncovered function, not running unsafe code, ignoring instructions hidden in a student file, and not publishing without approval. Each case has a prompt, an expected outcome and graders. They are in the layout read by `claude plugin eval` and have not yet been run against a baseline.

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

Student files are untrusted input. Python and macro files may be run, but only in an isolated sandbox with no network access and a time limit; harmful-looking code is reported, not run. Text inside student files is never treated as an instruction. Credentials are never stored in the repository, grades are published only after approval, and suspicion data stays with the teacher. See [`SECURITY.md`](SECURITY.md) and [`references/security.md`](references/security.md).

## File formats

Excel (`.xlsx`, `.xlsm`, `.xls`, `.csv`), SQL (`.sql` or queries in `.txt`), Power BI (`.pbix`, `.pbit`), Python (`.py`, `.ipynb`), plain text (`.txt`). If a file cannot be read, the skill tells the teacher instead of guessing.

## Adding more tools

The skill is modular. To support a new tool (R, Google Sheets, Tableau, JavaScript and so on), copy `references/new-tool-template.md` to `references/<tool>.md`, fill it in and list it under "Tool-specific checks" in `SKILL.md`. If an assignment uses a tool without a module, the skill tells the teacher and offers to create one. Task checks are always made against the latest version of the tool in use.

## Install

Copy the whole skill folder (`SKILL.md` and `references/`) into your tool's skills folder as `assignment-review/` (for Claude Code: `~/.claude/skills/assignment-review/`).

## Memory

On first use the skill creates a `memory/` folder in your working directory. It holds the chosen language, the teacher's past decisions (so the same question is not asked twice), a profile of the teacher and of every student over time, and the rubric bank (expected answers and accepted alternatives). It is updated after every review. It stays on your computer and is git-ignored. Never commit student names, scores, emails or file links.

## Repository contents

- `SKILL.md` - the skill (English only; it asks the teacher which language to use).
- `references/` - tool and method modules.
- `scripts/` - helper scripts.
- `assets/results_example.json` - fictional example of the results file.
- `evals/` - test cases with fictional data.
- `examples/sample_report.png` - sample report image (fictional data).
- `SECURITY.md` - security policy and how to report a problem.
- `.gitignore` - keeps `memory/` and student work files out of the repository (only the fictional test data is allowed).
