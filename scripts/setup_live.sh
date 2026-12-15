#!/usr/bin/env bash
# One-time setup for live lessons on macOS (also works on Linux if OBS is installed): OBS, remote-control port,
# lesson profile/scene, Python packages.   Run:  bash scripts/setup_live.sh
# Checked statically (bash -n, shellcheck) and in a Linux sandbox with stubs; not yet run on a real Mac.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
cfg="$HOME/.assignment-review"; mkdir -p "$cfg"

if [[ "$(uname)" == "Darwin" ]]; then
  obs="$HOME/Library/Application Support/obs-studio"
  scene_src="$repo/assets/obs/Lesson_scene_mac.json"
  if [[ ! -d "/Applications/OBS.app" ]]; then
    command -v brew >/dev/null || { echo "Homebrew is required: https://brew.sh"; exit 1; }
    brew install --cask obs
  else echo "OBS already installed."; fi
else
  obs="$HOME/.config/obs-studio"; scene_src="$repo/assets/obs/Lesson_scene.json"
fi
# macOS names the process "OBS" (capital letters), Linux "obs": match both
pgrep -xi obs >/dev/null 2>&1 && { echo "Close OBS first, then run this script again."; exit 1; }

mkdir -p "$obs/basic/profiles/Lesson" "$obs/basic/scenes" "$obs/plugin_config/obs-websocket"
cp "$repo/assets/obs/Lesson_basic.ini" "$obs/basic/profiles/Lesson/basic.ini"
cp "$scene_src" "$obs/basic/scenes/Lesson.json"

pwfile="$cfg/obs_password.txt"
# (not "tr </dev/urandom | head": SIGPIPE makes that pipeline fail under pipefail and the script would stop here)
[[ -s "$pwfile" ]] || { openssl rand -hex 12 | tr -d '\n' >"$pwfile"; chmod 600 "$pwfile"; }
pw="$(cat "$pwfile")"
printf '{"server_enabled": true, "server_port": 4455, "alerts_enabled": false, "auth_required": true, "server_password": "%s"}\n' "$pw" \
  >"$obs/plugin_config/obs-websocket/config.json"

command -v python3 >/dev/null || { echo "python3 not found. On a Mac run: xcode-select --install   (or brew install python), then run this script again."; exit 1; }
pkgs="openpyxl websocket-client google-api-python-client google-auth-oauthlib"
# shellcheck disable=SC2086  # $pkgs is a fixed list of package names
if ! python3 -m pip install --user $pkgs 2>/dev/null; then
  # Homebrew Python refuses system-wide/--user installs (PEP 668): use a private virtual environment instead.
  python3 -m venv "$cfg/venv"
  "$cfg/venv/bin/python" -m pip install $pkgs
  echo "Packages were installed into $cfg/venv. Run the live scripts with $cfg/venv/bin/python instead of python3."
fi

cat <<'MSG'

Done. Next:
1. Open OBS, choose Profile > Lesson and Scene Collection > Lesson.
2. macOS asks for permission: System Settings > Privacy & Security > Screen Recording (enable OBS) and Microphone (enable OBS). Restart OBS afterwards.
3. Student voices: macOS 13+ can capture app/system audio in OBS directly ("macOS Audio Capture" source). On older macOS install BlackHole (brew install blackhole-2ch) and select it as the audio source.
4. YouTube access (one time, manual): references/live-lesson.md.
MSG
