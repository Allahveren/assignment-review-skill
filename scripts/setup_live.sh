#!/usr/bin/env bash
# One-time setup for live lessons on macOS (also works on Linux if OBS is installed): OBS, remote-control port,
# lesson profile/scene, Python packages.   Run:  bash scripts/setup_live.sh
# Not tested on a real Mac yet; report any error.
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
pgrep -x obs >/dev/null 2>&1 && { echo "Close OBS first, then run this script again."; exit 1; }

mkdir -p "$obs/basic/profiles/Lesson" "$obs/basic/scenes" "$obs/plugin_config/obs-websocket"
cp "$repo/assets/obs/Lesson_basic.ini" "$obs/basic/profiles/Lesson/basic.ini"
cp "$scene_src" "$obs/basic/scenes/Lesson.json"

pwfile="$cfg/obs_password.txt"
[[ -s "$pwfile" ]] || { LC_ALL=C tr -dc 'A-Za-z0-9' </dev/urandom | head -c 24 >"$pwfile"; chmod 600 "$pwfile"; }
pw="$(cat "$pwfile")"
printf '{"server_enabled": true, "server_port": 4455, "alerts_enabled": false, "auth_required": true, "server_password": "%s"}\n' "$pw" \
  >"$obs/plugin_config/obs-websocket/config.json"

python3 -m pip install --user websocket-client google-api-python-client google-auth-oauthlib

cat <<'MSG'

Done. Next:
1. Open OBS, choose Profile > Lesson and Scene Collection > Lesson.
2. macOS asks for permission: System Settings > Privacy & Security > Screen Recording (enable OBS) and Microphone (enable OBS). Restart OBS afterwards.
3. Student voices: macOS 13+ can capture app/system audio in OBS directly ("macOS Audio Capture" source). On older macOS install BlackHole (brew install blackhole-2ch) and select it as the audio source.
4. YouTube access (one time, manual): references/live-lesson.md.
MSG
