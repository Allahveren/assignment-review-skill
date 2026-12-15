# SQL checks

- Ask the teacher which SQL dialect and version the course uses (SQLite, MySQL/MariaDB, PostgreSQL, SQL Server, Oracle) and keep the answer in `memory/`. Syntax valid in that dialect is accepted; do not mark dialect differences as errors.
- Check the result, not only the text: run the student's query on the course dataset and compare rows and columns with the expected result. A query that looks right but returns different rows is an Error.
- For local checking, SQLite is the simplest: load the course data into a local SQLite file (Python's built-in `sqlite3` module, no server needed) and run queries read-only. For dialect-specific features, use the teacher's real database through a read-only account.
- Never run submitted statements that modify or drop data (`DROP`, `DELETE`, `UPDATE`, `ALTER`, `TRUNCATE`) against a real database. Run them only on a disposable copy.
- Constructs not yet covered (for example window functions, CTEs) go to the teacher's allowed/not allowed list (SKILL.md 5a); they are Errors only if ruled not allowed.
- Accept alternative queries (JOIN vs subquery) that give the correct result, unless the task explicitly requires one of them (for example "use JOIN"); then the other approach is an Error.
- Copying and AI signals: identical aliases, identical unusual structure or formatting, identical mistakes.
