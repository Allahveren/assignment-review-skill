#!/usr/bin/env python3
"""Create a free Jitsi room link for a group session and a draft Classroom announcement.

Usage: live_link.py --group DA1126 [--session 3] [--date 2026-12-14]
Without --session the link is meant for the whole course (one link, reused every lesson).
Prints the link and the announcement text. Nothing is published anywhere.
"""
import argparse
import re
import secrets
import unicodedata


# Azerbaijani letters that have no ASCII decomposition would otherwise be dropped (e.g. "Əlaqə" -> "laq")
AZ = str.maketrans({"ə": "e", "Ə": "E", "ı": "i", "İ": "I", "ş": "s", "Ş": "S", "ç": "c", "Ç": "C",
                    "ğ": "g", "Ğ": "G", "ö": "o", "Ö": "O", "ü": "u", "Ü": "U"})


def slug(text: str) -> str:
    text = unicodedata.normalize("NFC", text).translate(AZ)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "", text) or "Group"


def make_link(group: str, session: str) -> str:
    # The random suffix makes the room hard to guess; do not reuse links between groups.
    return f"https://meet.jit.si/{slug(group)}{'-S' + slug(session) if session else ''}-{secrets.token_hex(4)}"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--group", required=True)
    p.add_argument("--session", default="", help="omit for one link for the whole course")
    p.add_argument("--date", default="")
    a = p.parse_args()
    link = make_link(a.group, a.session)
    when = f" ({a.date})" if a.date else ""
    print(f"LINK: {link}\n")
    print("DRAFT ANNOUNCEMENT (show to the teacher first, do not post without approval):")
    label = f"Session {a.session}{when}" if a.session else "Course"
    print(f"{label} online lesson link: {link}\nPlease join with your camera on.")


if __name__ == "__main__":
    main()
