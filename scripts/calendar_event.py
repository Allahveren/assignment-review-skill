#!/usr/bin/env python3
"""Create a recurring Google Calendar event with the lesson link and reminders, only after approval.

Without --confirm it only prints the event (dry run).
Example:
  calendar_event.py --group DA1126 --link https://meet.jit.si/DA1126-ab12 \
      --days MO,WE --time 19:00 --minutes 90 --start 2026-12-14 --count 24 \
      --attendee a@x.com --attendee b@x.com
Reminders: popup 60 and 10 minutes before for the teacher; students get the invitation reminders
(email 60 minutes before). Not tested against the live API in this repository.
"""
import argparse
import datetime as dt
import os
import sys


def build_event(a) -> dict:
    start = dt.datetime.fromisoformat(f"{a.start}T{a.time}")
    end = start + dt.timedelta(minutes=a.minutes)
    event = {
        "summary": f"{a.group} lesson",
        "description": f"Online lesson link: {a.link}\nPlease join with your camera on.",
        "location": a.link,
        "start": {"dateTime": start.isoformat(), "timeZone": a.tz},
        "end": {"dateTime": end.isoformat(), "timeZone": a.tz},
        "recurrence": [f"RRULE:FREQ=WEEKLY;BYDAY={a.days};COUNT={a.count}"],
        "reminders": {"useDefault": False, "overrides": [
            {"method": "popup", "minutes": 60}, {"method": "popup", "minutes": 10},
            {"method": "email", "minutes": 60}]},
        "attendees": [{"email": e} for e in a.attendee],
    }
    return event


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--group", required=True)
    p.add_argument("--link", required=True)
    p.add_argument("--days", required=True, help="e.g. MO,WE (MO TU WE TH FR SA SU)")
    p.add_argument("--time", required=True, help="HH:MM, local time")
    p.add_argument("--minutes", type=int, default=90)
    p.add_argument("--start", required=True, help="first lesson date YYYY-MM-DD")
    p.add_argument("--count", type=int, default=24, help="number of lessons")
    p.add_argument("--tz", default="Asia/Baku")
    p.add_argument("--attendee", action="append", default=[], help="student email (repeatable)")
    p.add_argument("--confirm", action="store_true", help="the teacher approved this event")
    a = p.parse_args()

    ev = build_event(a)
    print(f"Event: {ev['summary']}\nFirst: {ev['start']['dateTime']} ({a.tz}), {a.minutes} min\n"
          f"Repeats: {ev['recurrence'][0]}\nLink: {a.link}\nInvited: {len(a.attendee)} people "
          f"{', '.join(a.attendee) or '(none: students use the Classroom announcement)'}")
    if not a.confirm:
        print("\nDry run. Nothing created. Re-run with --confirm after the teacher approves.")
        return

    from googleapiclient.discovery import build
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import google_auth

    cal = build("calendar", "v3", credentials=google_auth.credentials())
    res = cal.events().insert(calendarId="primary", body=ev, sendUpdates="all" if a.attendee else "none").execute()
    print(f"Created: {res.get('htmlLink')}")


if __name__ == "__main__":
    main()
