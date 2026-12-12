#!/usr/bin/env python3
"""Upload a lesson recording to the teacher's YouTube channel, only after approval.

Without --confirm it only prints what WOULD be uploaded (dry run).
Setup: references/live-lesson.md (OAuth client file, pip install google-api-python-client google-auth-oauthlib).
Default privacy is "unlisted". Not tested against the live API in this repository.
"""
import argparse
import os
import sys


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--file", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--privacy", default="unlisted", choices=["unlisted", "private", "public"])
    p.add_argument("--client-secret", default=os.path.expanduser("~/.assignment-review/client_secret.json"))
    p.add_argument("--token", default=os.path.expanduser("~/.assignment-review/google_token.json"))
    p.add_argument("--confirm", action="store_true", help="the teacher approved this upload")
    a = p.parse_args()

    if not os.path.isfile(a.file):
        sys.exit(f"File not found: {a.file}")
    print(f"File: {a.file}\nTitle: {a.title}\nPrivacy: {a.privacy}\nDescription: {a.description or '-'}")
    if not a.confirm:
        print("\nDry run. Nothing uploaded. Re-run with --confirm after the teacher approves.")
        return

    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import google_auth

    creds = google_auth.credentials(a.client_secret, a.token)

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
