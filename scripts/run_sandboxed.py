#!/usr/bin/env python3
"""Run a submitted Python file with limits, after a safety scan.

Usage: python3 scripts/run_sandboxed.py submission.py [--timeout 30] [--allow-flagged]

What it does: scans the code for risky patterns and stops if it finds any, copies the
file into a temporary folder, runs it there with a time limit, a memory limit and, where
the system allows it, no network. This is one layer of protection; the main one is to
run it inside a disposable environment (see references/security.md).
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

RISKY = {
    r"\bos\.(system|popen|remove|rmdir|unlink)\b": "operating system call or file removal",
    r"\bshutil\.rmtree\b": "recursive delete",
    r"\bsubprocess\b": "starts other programs",
    r"\b(eval|exec)\s*\(": "runs text as code",
    r"\b(socket|requests|urllib|http\.client|ftplib|smtplib)\b": "network access",
    r"\bos\.environ\b|\bgetenv\b": "reads environment variables (possible credentials)",
    r"(\.ssh|\.aws|\.config|\.env\b|id_rsa)": "credential path",
    r"\b(base64|marshal|pickle)\b": "encoded or serialized code",
    r"__import__": "dynamic import",
}
MAX_FILE_BYTES = 1024 * 1024  # 1 MB: far above any course exercise; larger files are suspicious
MEMORY_LIMIT = 512 * 1024 * 1024  # 512 MB: enough for course exercises, small enough to stop runaway code


def scan(text: str) -> list:
    return [f"{why} (pattern: {pat})" for pat, why in RISKY.items() if re.search(pat, text)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--timeout", type=int, default=30)
    ap.add_argument("--allow-flagged", action="store_true", help="only after the teacher saw the findings")
    args = ap.parse_args()
    try:
        if os.path.getsize(args.file) > MAX_FILE_BYTES:
            print(f"STOPPED. The file is larger than {MAX_FILE_BYTES} bytes. Tell the teacher; do not run it.")
            return 3
        with open(args.file, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as err:
        print(f"Cannot read file: {err}", file=sys.stderr)
        return 2
    findings = scan(text)
    if findings and not args.allow_flagged:
        print("STOPPED. The code contains risky patterns. Tell the teacher; do not run it:")
        for f in findings:
            print(" -", f)
        return 3

    work = tempfile.mkdtemp(prefix="submission_")
    try:
        target = os.path.join(work, "submission.py")
        shutil.copy(args.file, target)
        cmd = [sys.executable, "-I", target]
        if shutil.which("unshare"):
            cmd = ["unshare", "-rn"] + cmd  # new empty network namespace
        else:
            print("Note: 'unshare' not found, network is not blocked. Use a disposable environment.")

        def limit():
            try:
                import resource
                resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))
            except (ImportError, ValueError, OSError):
                pass

        try:
            done = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=args.timeout,
                                  preexec_fn=limit, env={"PATH": os.environ.get("PATH", "")})
        except subprocess.TimeoutExpired:
            print(f"STOPPED. Ran longer than {args.timeout} s.")
            return 4
        print("--- stdout ---\n" + done.stdout[-4000:])
        if done.stderr:
            print("--- stderr ---\n" + done.stderr[-2000:])
        return done.returncode
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
