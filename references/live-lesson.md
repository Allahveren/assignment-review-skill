# Live lesson: free link, recording, YouTube upload

Free route for teachers on a personal Gmail account (no paid Zoom/Meet). Facts checked Dec 2026: Google Meet free limits group calls to 60 min and has no recording; Classroom's own Meet link needs Workspace for Education. Jitsi (meet.jit.si) is free but the room creator must sign in (Google/GitHub). Jitsi's call length limit is not documented: confirm it in the test lesson (below).

## Per lesson (the assistant does this)
1. Run `python scripts/live_link.py --group <group> --session <n> [--date <date>]`. One new link per group and session.
2. Show the link and the draft announcement to the teacher. Post to Classroom only after approval (see `references/classroom.md`).
3. Remind the teacher: open the link, sign in as moderator, start OBS recording.
4. After the lesson, ask for the recording path. Show title, description and privacy (default `unlisted`). Run `scripts/youtube_upload.py` as a dry run first; add `--confirm` only after the teacher says to upload.
5. Never upload or post without that approval. Keep recordings out of the repo (`*.mp4` must stay untracked; recordings may show student faces).

## One-time setup on Windows (automatic part)
Run `powershell -ExecutionPolicy Bypass -File scripts\setup_live.ps1` once. It installs OBS (winget), copies the `Lesson` profile and scene (`assets/obs/`), enables OBS's local remote-control port with a random password stored in `~/.assignment-review/`, and installs the Python packages. After that the assistant controls recording with `python scripts/live_record.py start|pause|resume|stop|status` (`stop` prints the file path). Not tested on a real Windows machine yet: if OBS shows the scene without a screen, add the sources by hand as below. Still manual: choosing the Jitsi window in OBS, and the YouTube OAuth step.

## One-time setup on macOS
Run `bash scripts/setup_live.sh` (needs Homebrew; installs OBS with `brew install --cask obs`, copies the profile and `Lesson_scene_mac.json`, enables the local port, installs Python packages). Then grant OBS *Screen Recording* and *Microphone* in System Settings > Privacy & Security and restart OBS. Student voices: macOS 13+ can capture app/system audio inside OBS; on older macOS use BlackHole. The script also creates `~/.assignment-review/venv` if the system Python refuses installs (then run the live scripts with `~/.assignment-review/venv/bin/python`). Not tested on a real Mac yet; see `references/macos.md`. The same `live_record.py` commands work. Jitsi runs in Chrome, Firefox, Edge, Safari or the Jitsi Meet desktop app; for OBS use Chrome or the desktop app and select that window in *Window Capture*.

## Manual setup details (fallback)
1. **OBS Studio**: install from obsproject.com. Scene sources: *Display Capture* (shared screen), *Window Capture* (the Jitsi window, so student cameras are recorded), *Audio Output Capture* (students' voices), *Audio Input Capture* (microphone). Settings > Output: format `mkv` (safe if it crashes), later File > Remux Recordings to mp4.
2. **Pause and resume**: OBS Controls > Pause Recording (the file continues; no length limit except disk space). Stopping and starting again creates a second file; upload both or join them.
3. **YouTube channel**: verify the channel (youtube.com/verify) if uploads of long videos are blocked.
4. **Upload access**: in Google Cloud Console create a project, enable *YouTube Data API v3*, create an *OAuth client ID* of type Desktop app, download the JSON to `~/.assignment-review/client_secret.json`. First `--confirm` run opens a browser to sign in. Install: `pip install google-api-python-client google-auth-oauthlib`. Note: new unverified API projects may be restricted to `private` uploads until Google audits them; if so, upload as private and change privacy in YouTube Studio.
5. **Test lesson**: 2 people, 70+ minutes, OBS recording with a pause in the middle. Check that Jitsi does not cut the call, the recording has screen, camera and sound, and a short dry-run upload works.

## Limits to tell the teacher honestly
- Jitsi duration is unverified until the test lesson.
- Free meet.jit.si has no guaranteed uptime; keep the OBS recording as the primary copy.
- The upload script is not tested against the live API in this repository.
