#!/usr/bin/env python3
"""Upload a lesson recording to the teacher's YouTube channel, only after approval.

This script never creates a channel or a playlist. Use --list to show the existing ones, ask the teacher
which to use, then pass --playlist-id. Create a new playlist only if the teacher says none exists (in YouTube Studio).

Without --confirm it only prints what WOULD be uploaded (dry run).
Setup: references/live-lesson.md (OAuth client file, pip install google-api-python-client google-auth-oauthlib).
Default privacy is "unlisted". Not tested against the live API in this repository.
"""
import argparse
import os
import sys


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--file")
    p.add_argument("--title")
    p.add_argument("--list", action="store_true", help="list the account's channels and playlists, then stop")
    p.add_argument("--playlist-id", default="", help="existing playlist to add the video to")
    p.add_argument("--description", default="")
    p.add_argument("--privacy", default="unlisted", choices=["unlisted", "private", "public"])
    p.add_argument("--client-secret", default=os.path.expanduser("~/.assignment-review/client_secret.json"))
    p.add_argument("--token", default=os.path.expanduser("~/.assignment-review/google_token.json"))
    p.add_argument("--confirm", action="store_true", help="the teacher approved this upload")
    a = p.parse_args()

    if a.list:
        from googleapiclient.discovery import build
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import google_auth
        yt = build("youtube", "v3", credentials=google_auth.credentials(a.client_secret, a.token))
        chans = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
        print("Channels:" if chans else "No channel found on this account.")
        for c in chans:
            print(f"  {c['snippet']['title']}  ({c['id']})")
        pls = yt.playlists().list(part="snippet", mine=True, maxResults=50).execute().get("items", [])
        print("Playlists:" if pls else "No playlists found.")
        for pl in pls:
            print(f"  {pl['snippet']['title']}  (--playlist-id {pl['id']})")
        return
    if not a.file or not a.title:
        sys.exit("--file and --title are required (or use --list).")
    if not os.path.isfile(a.file):
        sys.exit(f"File not found: {a.file}")
    print(f"File: {a.file}\nTitle: {a.title}\nPrivacy: {a.privacy}\nPlaylist: {a.playlist_id or "none"}\nDescription: {a.description or '-'}")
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
    if a.playlist_id:
        yt.playlistItems().insert(part="snippet", body={"snippet": {
            "playlistId": a.playlist_id,
            "resourceId": {"kind": "youtube#video", "videoId": resp["id"]}}}).execute()
        print("Added to the playlist.")
    print(f"Done: https://youtu.be/{resp['id']}")


if __name__ == "__main__":
    main()
