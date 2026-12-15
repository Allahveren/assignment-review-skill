#!/usr/bin/env python3
"""Control OBS recording through obs-websocket: start | pause | resume | stop | status.

Needs: pip install websocket-client; OBS running; password in ~/.assignment-review/obs_password.txt
(created by scripts/setup_live.ps1 on Windows or scripts/setup_live.sh on macOS). Local connection only. `stop` prints the recording file path.
"""
import argparse
import base64
import hashlib
import json
import os
import sys

try:
    import websocket  # websocket-client
except ImportError:
    sys.exit("websocket-client is missing. Run the setup script (setup_live.ps1 / setup_live.sh) or: python3 -m pip install websocket-client")

REQ = {"start": "StartRecord", "pause": "PauseRecord", "resume": "ResumeRecord",
       "stop": "StopRecord", "status": "GetRecordStatus"}


def _auth(password: str, salt: str, challenge: str) -> str:
    secret = base64.b64encode(hashlib.sha256((password + salt).encode()).digest()).decode()
    return base64.b64encode(hashlib.sha256((secret + challenge).encode()).digest()).decode()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=REQ)
    p.add_argument("--port", type=int, default=4455)
    p.add_argument("--password-file", default=os.path.expanduser("~/.assignment-review/obs_password.txt"))
    a = p.parse_args()
    password = ""
    if os.path.exists(a.password_file):
        with open(a.password_file, encoding="utf-8-sig") as fh:  # utf-8-sig: tolerate a BOM written by Windows PowerShell
            password = fh.read().strip()

    try:
        ws = websocket.create_connection(f"ws://127.0.0.1:{a.port}", timeout=10)
    except OSError:
        sys.exit("Cannot reach OBS. Is OBS open and is the remote port enabled (setup_live.ps1 / setup_live.sh)?")
    hello = json.loads(ws.recv())["d"]
    ident = {"rpcVersion": 1}
    if "authentication" in hello:
        ident["authentication"] = _auth(password, hello["authentication"]["salt"],
                                        hello["authentication"]["challenge"])
    ws.send(json.dumps({"op": 1, "d": ident}))
    json.loads(ws.recv())  # Identified
    ws.send(json.dumps({"op": 6, "d": {"requestType": REQ[a.action], "requestId": "1"}}))
    while True:
        msg = json.loads(ws.recv())
        if msg.get("op") == 7:
            d = msg["d"]
            break
    ws.close()
    if not d["requestStatus"]["result"]:
        sys.exit(f"OBS refused: {d['requestStatus'].get('comment', 'unknown error')}")
    data = d.get("responseData", {})
    print(json.dumps(data) if data else f"{a.action}: ok")


if __name__ == "__main__":
    main()
