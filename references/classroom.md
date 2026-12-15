# Google Classroom workflow

Contents: before you start, reading, plan and approval, publishing, fallbacks.

**Before you start:** the connector or the signed-in Chrome must use the Google account that holds the groups. Show that account's e-mail and get the teacher's yes before reading anything (`SKILL.md` step 1). A separate Chrome profile for course work is recommended. If no course matches the group name, first report a probable wrong account. Do not write the e-mail into any file in the repository.

1. **Read:** list all assignments of the course. For each, read the task text, the maximum points and the due date (use them; ask only when missing), and the student submissions (files, submission times, state).
   - **Returned** (grade already returned to the student): final, skip it.
   - **Not returned** (turned in, draft grade or no grade yet): review it, including work submitted after the due date.
   The most recently opened assignment is the latest session and gets the full roster; earlier ones only their unreturned work. Compare submission times with that assignment's own due date: work late by more than 24 h gets the automatic late penalty (`SKILL.md` step 6). Show the confirmation list (`SKILL.md` step 1a) before reviewing.
2. **Review:** follow the main steps in `SKILL.md`.
3. **Plan:** run `python3 scripts/publish_plan.py plan results.json plan.json` and `python3 scripts/publish_plan.py validate plan.json`. Show the plan (grade and comment per student, earlier sessions listed under their own assignment) to the teacher. Nothing has been published yet.
4. **Approval:** the teacher approves the plan, or edits it. Set `approved` to true only after the teacher says so, then run `python3 scripts/publish_plan.py validate plan.json --require-approval`; it must pass before anything is written to Classroom.
5. **Publish:** only for an approved plan. Enter each grade as a draft grade in the assignment it belongs to, post the short comment as a private comment on that student's submission, and return grades only if the teacher says so. Students with "Extension granted", "Excused" or "Not submitted" get no grade entry; the teacher decides about non-submitters, so never ask what to write for them. List them for the teacher at the very end as information. Read back each entry after writing to confirm it saved.
6. **Verify and report:** list every operation that failed or was not finished and tell the teacher; never say publishing is complete when it is not.
7. **Feedback files (after approval, with the grades):** each student's annotated copy (`references/student-feedback.md`) is delivered so students can read their mistakes before the lesson and the lesson can focus only on questions. The teacher has chosen (default, saved as `feedback_delivery: shared_material` in `memory/settings.json`): ONE **Material** in that session's Classroom topic, titled in the teacher's language like "Session N: task results", for the whole group, with every student's annotated file attached. Consequence the teacher has accepted: every student can open every file, so each student sees the others' work and mistakes. Because of that, name each file so the owner is clear, keep the file content to the task and its feedback (no suspicion, no copying/AI remarks, no scores of other students unless the teacher wants scores in the file), and remind the teacher of this once before the first publication. If the teacher later wants privacy, the alternatives are `per_student_material` (one Material per student, assigned only to that student) and `drive_link` (file shared view-only with that student, link in the private comment). Before creating anything, show the teacher the Material title, topic and file list. After creating, open the Material once to verify the attachments; list any that failed. Not-submitted students get no file. Earlier-session work goes to its own session's topic.
8. **Report:** save the Excel report as a new file for this session. Upload it to the teacher's Drive only if the teacher wants it.

Permissions: use the teacher's own account. Reading needs permission to view courses and submissions; writing needs permission to grade and comment. If a connector asks for broader access than this, tell the teacher before accepting.

Fallbacks: no connector available means working in the teacher's signed-in browser, confirming each step; if that also fails, give the grades and comments as a ready-to-paste table.

Never publish suspicion data, the full report or another student's name to a student.
