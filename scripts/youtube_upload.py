#!/usr/bin/env python3
"""Upload a lesson recording to the teacher's YouTube channel, only after approval.

Without --confirm it only prints what WOULD be uploaded (dry run).
Setup: references/live-lesson.md (OAuth client file, pip install google-api-python-client google-auth-oauthlib).
Default privacy is "unlisted". Not tested against the live API in this repository.
"""
import argparse
import os
import sys

SCOPE = ["https://www.googleapis.com/auth/youtube.upload"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--file", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--privacy", default="unlisted", choices=["unlisted", "private", "public"])
    p.add_argument("--client-secret", default=os.path.expanduser("~/.assignment-review/client_secret.json"))
    p.add_argument("--token", default=os.path.expanduser("~/.assignment-review/youtube_token.json"))
    p.add_argument("--confirm", action="store_true", help="the teacher approved this upload")
    a = p.parse_args()

    if not os.path.isfile(a.file):
        sys.exit(f"File not found: {a.file}")
    print(f"File: {a.file}\nTitle: {a.title}\nPrivacy: {a.privacy}\nDescription: {a.description or '-'}")
    if not a.confirm:
        print("\nDry run. Nothing uploaded. Re-run with --confirm after the teacher approves.")
        return

    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = None
    if os.path.exists(a.token):
        creds = Credentials.from_authorized_user_file(a.token, SCOPE)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds = InstalledAppFlow.from_client_secrets_file(a.client_secret, SCOPE).run_local_server(port=0)
        os.makedirs(os.path.dirname(a.token), exist_ok=True)
        with open(a.token, "w", encoding="utf-8") as f:
            f.write(creds.to_json())
        try:
            os.chmod(a.token, 0o600)  # the token gives access to the YouTube account: owner only (no effect on Windows)
        except OSError:
            pass

    yt = build("youtube", "v3", credentials=creds)
    body = {"snippet": {"title": a.title, "description": a.description},
            "status": {"privacyStatus": a.privacy, "selfDeclaredMadeForKids": False}}
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(a.file, chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"Uploaded {int(status.progress() * 100)}%")
    print(f"Done: https://youtu.be/{resp['id']}")


if __name__ == "__main__":
    main()
