# Docker setup (only needed to run student Python code)

Not needed for reading/static review, Excel or SQL. Docker is the only place where submitted Python may run (`references/security.md`).

## Windows
1. Turn on virtualization in BIOS if it is off (Task Manager > Performance > CPU shows "Virtualization: Enabled").
2. Install Docker Desktop from docker.com (use the WSL 2 backend; the installer offers to set it up). Restart if asked.
3. Start Docker Desktop and wait until it says it is running.
4. Open PowerShell and check: `docker info` (no error) and `docker run --rm hello-world`.
5. Download the Python image once: `docker pull python:3.12-slim`.
6. Try the script: `python scripts/run_sandboxed.py file.py --run`.

Note: Docker Desktop may need a licence for some larger companies; check the terms for your organisation.

## macOS / Linux
Install Docker Desktop (macOS) or Docker Engine (Linux), then do steps 4-6 above.

## If it does not work
- `docker info` fails: Docker Desktop is not started, or WSL 2 / virtualization is off.
- The script prints "Docker is not available": it did not run the code. Review statically instead.
- Never run submitted code outside Docker as a workaround.
