"""Shared Google sign-in for the live-lesson scripts (YouTube upload + Calendar events).

One-time sign-in: the token is stored in ~/.assignment-review/google_token.json.
Setup: references/live-lesson.md.
"""
import os

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.force-ssl",  # list channels/playlists, add to a playlist
          "https://www.googleapis.com/auth/calendar.events"]
CFG = os.path.expanduser("~/.assignment-review")
CLIENT_SECRET = os.path.join(CFG, "client_secret.json")
TOKEN = os.path.join(CFG, "google_token.json")


def credentials(client_secret: str = CLIENT_SECRET, token: str = TOKEN):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow

    creds = Credentials.from_authorized_user_file(token, SCOPES) if os.path.exists(token) else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds = InstalledAppFlow.from_client_secrets_file(client_secret, SCOPES).run_local_server(port=0)
        os.makedirs(os.path.dirname(token), exist_ok=True)
        with open(token, "w", encoding="utf-8") as f:
            f.write(creds.to_json())
        try:
            os.chmod(token, 0o600)  # the token gives access to the account: owner only (no effect on Windows)
        except OSError:
            pass
    return creds
