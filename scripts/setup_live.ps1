# One-time setup for live lessons on Windows: OBS Studio, remote-control port, lesson profile/scene, Python packages.
# Run in PowerShell:  powershell -ExecutionPolicy Bypass -File scripts\setup_live.ps1
# Not tested on a real Windows machine yet; report any error.
$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$cfg = Join-Path $env:USERPROFILE ".assignment-review"
New-Item -ItemType Directory -Force $cfg | Out-Null

# 1. Install OBS (skip if present)
if (-not (Test-Path "C:\Program Files\obs-studio\bin\64bit\obs64.exe")) {
    winget install --id OBSProject.OBSStudio -e --accept-source-agreements --accept-package-agreements
    if ($LASTEXITCODE -ne 0) { throw "OBS installation failed." }
} else { Write-Host "OBS already installed." }

# 2. Lesson profile and scene collection (OBS must be closed)
if (Get-Process obs64 -ErrorAction SilentlyContinue) { throw "Close OBS first, then run this script again." }
$obs = Join-Path $env:APPDATA "obs-studio"
$prof = Join-Path $obs "basic\profiles\Lesson"
New-Item -ItemType Directory -Force $prof, (Join-Path $obs "basic\scenes") | Out-Null
Copy-Item (Join-Path $repo "assets\obs\Lesson_basic.ini") (Join-Path $prof "basic.ini") -Force
Copy-Item (Join-Path $repo "assets\obs\Lesson_scene.json") (Join-Path $obs "basic\scenes\Lesson.json") -Force

# 3. Remote-control port (obs-websocket, built into OBS 28+), local only, random password
$pwFile = Join-Path $cfg "obs_password.txt"
if (-not (Test-Path $pwFile)) {
    $pw = -join ((48..57 + 65..90 + 97..122) | Get-Random -Count 24 | ForEach-Object { [char]$_ })
    Set-Content -Path $pwFile -Value $pw -NoNewline
}
$pw = Get-Content $pwFile -Raw
$wsDir = Join-Path $obs "plugin_config\obs-websocket"
New-Item -ItemType Directory -Force $wsDir | Out-Null
@{ server_enabled = $true; server_port = 4455; alerts_enabled = $false; auth_required = $true; server_password = $pw } |
    ConvertTo-Json | Set-Content (Join-Path $wsDir "config.json")

# 4. Python packages
$py = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } elseif (Get-Command python -ErrorAction SilentlyContinue) { "python" } else { throw "Python 3 is not installed (python.org or: winget install Python.Python.3.12)." }
& $py -m pip install --user websocket-client google-api-python-client google-auth-oauthlib
if ($LASTEXITCODE -ne 0) { throw "pip install failed." }

Write-Host "`nDone. Next: open OBS, choose Profile > Lesson and Scene Collection > Lesson, then in the 'Jitsi window' source pick the Jitsi window during the lesson."
Write-Host "YouTube access (one time, manual): see references/live-lesson.md step 4."
