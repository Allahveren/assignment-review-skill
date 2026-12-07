# Python checks

- Default is to read the code, not run it (`scripts/run_sandboxed.py file.py`). Run only if the teacher asks, with `--run`, which uses Docker (no network, read-only, limits). No Docker means no run, and the code is judged statically. See `references/security.md`.
- Check output against the expected result, not only that the code runs. For notebooks, run all cells top to bottom.
- Flag libraries, methods and syntax not covered by the syllabus as Errors; style issues (names, spacing) as Warnings.
- Accept alternative solutions that give the correct result with covered methods.
- Copying and AI signals: identical variable names and comments, identical unusual structure, comment style unlike the student's earlier work, very polished docstrings in a beginner submission.
- Report cell/line numbers and the correct version.
