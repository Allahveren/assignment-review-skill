# assignment-review-skill

A skill that reviews course assignments. Starting tools: Excel, SQL, Power BI, Python, statistics. It is not tied to any teacher, group or Drive, and works the same for everyone.

## What it does

- Asks for the group, task number, deadline and syllabus before every review.
- Grades out of 10 (each sheet 1 / 0.5 / 0) and sorts findings into Correct, Warning and Error.
- Marks late and missing submissions, and estimates copying and AI-use suspicion (never an automatic deduction).
- Builds a 3-sheet Excel report with short Classroom feedback. Nothing is published without the teacher's approval.
- Prepares questions for the next session.

## Files

- `SKILL.md` - the skill (English only, read by the AI). The skill asks the teacher which language to use and saves the choice locally.
- `examples/sample_report.png` - one sample image of the 3-sheet report (6 fictional students), including copying and AI suspicion.
- `.gitignore` - keeps the local `memory/` folder and all student work files out of the repository.

## Install

Put `SKILL.md` into your tool's skills folder as `assignment-review/SKILL.md` (for Claude Code: `~/.claude/skills/assignment-review/`).

## Memory

On first use the skill creates a `memory/` folder in your working directory: student history, rubric bank, teacher style. It stays on your computer and is git-ignored. Never commit student names, scores, emails or file links.

## Example (fictional students)

The 3 report sheets: overall summary with copying/AI suspicion, errors, student analysis. The content is not tied to a single tool.

![Sample report](examples/sample_report.png)
