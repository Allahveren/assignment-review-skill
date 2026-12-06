# Excel checks

- Read formulas and cached values separately (formula text via openpyxl with `data_only=False`, results with `data_only=True`). A formula that looks right can still return a wrong result.
- Check the exact ranges named in the task and the cell the series must be filled to.
- Verify Excel 365 compatibility: flag old menus, old color names and functions replaced in 365 (tell the teacher briefly).
- Accept alternative formulas that meet the condition, give the right result, use covered topics and show the skill the task assesses. If the task names a function (for example SUMIF), manual addition or another function is an Error even with the right result.
- Look for: hard-coded numbers instead of references, missing absolute references, merged cells that break ranges, hidden sheets/rows, values pasted over formulas.
- Copying signals: identical unusual formulas, identical mistakes, identical file metadata (author, created/modified time), identical sheet or named-range names.
- Report each issue with sheet and cell address, and a small image of the cell when possible.
- Macros (`.xlsm`): never open with macros enabled on the teacher's Excel. Read VBA statically or run it in a sandboxed copy (see `references/security.md`). Auto-run macros and shell calls are a stop-and-tell case.
