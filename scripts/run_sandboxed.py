#!/usr/bin/env python3
"""Check a submitted Python file. By default it is only READ, never run.

Usage: python3 scripts/run_sandboxed.py submission.py [--run] [--timeout 30]

Default (static): parses the file with `ast` and lists risky calls and imports. Nothing is
executed. The list is a hint for the teacher, not a proof that the code is safe.

--run (opt-in): runs the file only inside Docker with no network, a read-only file system,
no capabilities and memory/CPU/process limits. If Docker is not available (for example on a
Windows PC without Docker) the script says so and stays static. It never runs code on the
host. Works on Windows, macOS and Linux (no POSIX-only calls).
Exit codes: 0 ok, 2 unreadable, 3 findings/too large, 4 timeout, 5 not run (no isolation).
"""
import argparse
import ast
import os
import shutil
import subprocess
import sys
import tempfile
import uuid

RISKY_MODULES = {
    "os": "operating system access", "sys": "interpreter access", "subprocess": "starts other programs",
    "shutil": "file operations", "socket": "network access", "requests": "network access",
    "urllib": "network access", "http": "network access", "ftplib": "network access",
    "smtplib": "network access", "ctypes": "native code", "pickle": "serialized code",
    "marshal": "serialized code", "base64": "encoded code", "importlib": "dynamic import",
    "pathlib": "file access", "glob": "file access", "webbrowser": "opens programs",
}
RISKY_CALLS = {"eval": "runs text as code", "exec": "runs text as code", "compile": "builds code from text",
               "__import__": "dynamic import", "open": "file access", "getattr": "dynamic attribute access"}
MAX_FILE_BYTES = 1024 * 1024  # larger than any course exercise, so suspicious
IMAGE = "python:3.12-slim"


def scan(text: str) -> list:
    """Findings from the syntax tree. Unparsable code is itself reported."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError) as err:
        return [f"cannot be parsed ({type(err).__name__}); read it by hand"]
    found = []
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name.split(".")[0] for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module.split(".")[0]]
        for n in names:
            if n in RISKY_MODULES:
                found.append(f"line {node.lineno}: import {n}: {RISKY_MODULES[n]}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in RISKY_CALLS:
            found.append(f"line {node.lineno}: {node.func.id}(): {RISKY_CALLS[node.func.id]}")
        if isinstance(node, ast.Attribute) and node.attr.startswith("__") and node.attr.endswith("__"):
            found.append(f"line {node.lineno}: .{node.attr}: internals access")
    return sorted(set(found))


def docker_ready() -> bool:
    if not shutil.which("docker"):
        return False
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def docker_cmd(workdir: str, name: str = "submission-run") -> list:
    return ["docker", "run", "--rm", "--name", name, "--network", "none", "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--memory", "256m", "--cpus", "1", "--pids-limit", "64",
            "--user", "65534:65534", "--tmpfs", "/tmp:size=16m", "-v", f"{workdir}:/work:ro", "-w", "/work",
            IMAGE, "python", "-I", "submission.py"]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--run", action="store_true", help="run inside Docker (no network); needs Docker")
    ap.add_argument("--timeout", type=int, default=30)
    args = ap.parse_args()
    try:
        if os.path.getsize(args.file) > MAX_FILE_BYTES:
            print(f"STOPPED. The file is larger than {MAX_FILE_BYTES} bytes. Tell the teacher; it was not run.")
            return 3
        with open(args.file, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as err:
        print(f"Cannot read file: {err}", file=sys.stderr)
        return 2
    findings = scan(text)
    if findings:
        print("Static check: risky patterns found (a hint, not a full proof). Tell the teacher:")
        for f in findings:
            print(" -", f)
    else:
        print("Static check: no risky patterns found. This does not prove the code is safe.")
    if not args.run:
        print("The code was NOT run. Use --run only with Docker available.")
        return 3 if findings else 0
    if not docker_ready():
        print("Not run: Docker is not available here, so there is no real isolation. "
              "Only the static check above applies. Do not run the code on this computer.")
        return 5
    work = tempfile.mkdtemp(prefix="submission_")
    try:
        name = "submission-" + uuid.uuid4().hex[:12]
        shutil.copy(args.file, os.path.join(work, "submission.py"))
        os.chmod(work, 0o755)
        os.chmod(os.path.join(work, "submission.py"), 0o644)
        try:
            done = subprocess.run(docker_cmd(work, name), capture_output=True, text=True, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            # Timing out only stops the docker CLI, not the container, so kill it by name.
            subprocess.run(["docker", "kill", name], capture_output=True)
            print(f"STOPPED. Ran longer than {args.timeout} s; the container was killed.")
            return 4
        print("--- stdout ---\n" + done.stdout[-4000:])
        if done.stderr:
            print("--- stderr ---\n" + done.stderr[-2000:])
        return done.returncode
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
