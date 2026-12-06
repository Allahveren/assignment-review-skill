# Google Classroom workflow

Contents: reading, plan and approval, publishing, fallbacks.

1. **Read:** list the course, find the assignment, read the task text and the student submissions (files and submission times). Compare times with the deadline to mark late work.
2. **Review:** follow the main steps in `SKILL.md`.
3. **Plan:** run `python3 scripts/publish_plan.py plan results.json plan.json` and `python3 scripts/publish_plan.py validate plan.json`. Show the plan (grade and comment per student) to the teacher. Nothing has been published yet.
4. **Approval:** the teacher approves the plan, or edits it. Set `approved` to true only after the teacher says so, then run `python3 scripts/publish_plan.py validate plan.json --require-approval`; it must pass before anything is written to Classroom.
5. **Publish:** only for an approved plan. Enter each grade as a draft grade, post the short comment as a private comment on that student's submission, and return grades only if the teacher says so. Students with "Extension granted" or "Excused" get no grade entry. Read back each entry after writing to confirm it saved.
6. **Verify and report:** list every operation that failed or was not finished and tell the teacher; never say publishing is complete when it is not.
7. **Report:** save the Excel report as a new file for this session. Upload it to the teacher's Drive only if the teacher wants it.

Permissions: use the teacher's own account. Reading needs permission to view courses and submissions; writing needs permission to grade and comment. If a connector asks for broader access than this, tell the teacher before accepting.

Fallbacks: no connector available means working in the teacher's signed-in browser, confirming each step; if that also fails, give the grades and comments as a ready-to-paste table.

Never publish suspicion data, the full report or another student's name to a student.
