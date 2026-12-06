# Power BI checks

- `.pbix` / `.pbit` are zip archives. Read what you can: data model, relationships, measures (DAX), report pages and visuals. If the model cannot be read, use the student's screenshot or PDF and tell the teacher what could not be verified.
- Check: relationships and cardinality, measure logic (e.g. summing the wrong column), required visuals, slicers and filters, page layout requirements from the task.
- Data sources: list the sources and external connections in the file; never refresh or connect them (see `references/security.md`).
- If the task requires a specific DAX measure or technique, producing the same number another way does not satisfy it.
- Warnings: missing titles, formatting, naming. Errors: wrong measure, missing required visual or filter, wrong result.
- A Power BI MCP server (for example Microsoft's Power BI modeling MCP, if available to you) helps read and query the model. Without it, rely on the file contents and screenshots.
- Copying signals: identical page/visual names, identical measure names and DAX, identical file metadata.
