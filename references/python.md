# Python checks

- Default is to read the code, not run it (`scripts/run_sandboxed.py file.py`). Run only if the teacher asks, with `--run`, which uses Docker (no network, read-only, limits). No Docker means no run, and the code is judged statically. See `references/security.md`; Docker setup: `references/docker-setup.md`.
- Without `--run` the output cannot be checked by running. Judge the logic by reading, trace small inputs by hand, and write in the notes "not executed (static review)". This is a limitation of the check: it is not a student error and does not lower the score by itself. If a result looks doubtful and cannot be settled by reading, ask the teacher instead of guessing.
- With `--run`, check output against the expected result, not only that the code runs. For notebooks, run all cells top to bottom (in Docker only).
- Libraries, methods and syntax not yet covered are collected for the teacher's allowed/not allowed ruling (SKILL.md 5a), not marked as Errors alone; style issues (names, spacing) as Warnings.
- Accept alternative solutions that give the correct result with covered methods.
- Copying and AI signals: identical variable names and comments, identical unusual structure, comment style unlike the student's earlier work, very polished docstrings in a beginner submission.
- Report cell/line numbers and the correct version.
