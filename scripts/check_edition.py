#!/usr/bin/env python3
"""Check the editions folder before publishing.

Usage: python3 scripts/check_edition.py [YYYY-MM-DD ...]
With no dates, checks index.json and every edition it lists.
Exits non-zero and prints each problem if anything is wrong.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "editions"
SECTIONS = ["cyber", "ai-security", "ai", "policy", "national-security", "quantum", "off-hours"]
GROUPS = ["Soccer", "NFL", "NCAA football (Wake Forest)", "Cars", "Whisky", "Books", "Extreme sports"]
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME = re.compile(r"^(1[0-2]|[1-9]):[0-5]\d (AM|PM)$")
KEYS = {"section", "text", "source", "url", "date", "time", "top", "group", "updated"}

errors = []


def err(where, msg):
    errors.append(f"{where}: {msg}")


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        err(path.name, "file is missing")
    except json.JSONDecodeError as e:
        err(path.name, f"not valid JSON ({e})")
    return None


def check_edition(day):
    name = f"{day}.json"
    ed = load(ROOT / name)
    if ed is None:
        return
    if ed.get("date") != day:
        err(name, f"date is {ed.get('date')!r}, expected {day!r}")
    for k in ("updated", "window"):
        if not isinstance(ed.get(k), str) or not ed[k].strip():
            err(name, f"missing {k!r}")
    stories = ed.get("stories")
    if not isinstance(stories, list) or not stories:
        err(name, "no stories")
        return

    tops, urls = [], {}
    last_sec, last_group = -1, -1
    for i, s in enumerate(stories, 1):
        w = f"{name} story {i}"
        if not isinstance(s, dict):
            err(w, "is not an object")
            continue
        for k in s.keys() - KEYS:
            err(w, f"unknown field {k!r}")
        for k in ("section", "text", "source", "url", "date"):
            if not isinstance(s.get(k), str) or not s[k].strip():
                err(w, f"missing {k!r}")
        sec = s.get("section")
        if sec not in SECTIONS:
            err(w, f"unknown section {sec!r}")
        else:
            si = SECTIONS.index(sec)
            if si < last_sec:
                err(w, f"section {sec!r} is out of order")
            if si != last_sec:
                last_group = -1
            last_sec = si
        if sec == "off-hours":
            g = s.get("group")
            if g not in GROUPS:
                err(w, f"off-hours story needs a group from {GROUPS}, got {g!r}")
            else:
                gi = GROUPS.index(g)
                if gi < last_group:
                    err(w, f"group {g!r} is out of order")
                last_group = gi
            if "top" in s:
                err(w, "off-hours stories should not be on the Top tab")
        text = s.get("text", "")
        if isinstance(text, str) and text and not text.rstrip().endswith((".", "?", "!", ".”", '."')):
            err(w, "headline should be one sentence ending with a period")
        url = s.get("url", "")
        if isinstance(url, str):
            if not url.startswith("https://"):
                err(w, "url must start with https://")
            elif url in urls:
                err(w, f"same url as story {urls[url]}")
            else:
                urls[url] = i
        d = s.get("date", "")
        if isinstance(d, str) and not DATE.match(d):
            err(w, f"date {d!r} is not YYYY-MM-DD")
        elif isinstance(d, str) and d > day:
            err(w, f"date {d} is after the edition date")
        if "time" in s and not (isinstance(s["time"], str) and TIME.match(s["time"])):
            err(w, f"time {s['time']!r} should look like '10:37 AM'")
        if "top" in s:
            if isinstance(s["top"], bool) or not isinstance(s["top"], int) or s["top"] < 1:
                err(w, "top must be a whole number from 1")
            else:
                tops.append(s["top"])
        if "updated" in s and s["updated"] is not True:
            err(w, "updated should be true or left out")

    if sorted(tops) != list(range(1, len(tops) + 1)):
        err(name, f"top ranks should run 1..{len(tops)} with no gaps or repeats, got {sorted(tops)}")


def main(days):
    idx = load(ROOT / "index.json")
    listed = []
    if idx is not None:
        eds = idx.get("editions")
        if not isinstance(eds, list) or not eds:
            err("index.json", "needs a non-empty 'editions' list")
        else:
            for e in eds:
                if not isinstance(e, dict) or not DATE.match(str(e.get("date", ""))):
                    err("index.json", f"bad entry {e!r}")
                    continue
                if not isinstance(e.get("lead"), str) or not e["lead"].strip():
                    err("index.json", f"{e['date']} has no lead")
                listed.append(e["date"])
            if listed != sorted(listed, reverse=True):
                err("index.json", "editions must be newest first")
            if len(set(listed)) != len(listed):
                err("index.json", "an edition is listed twice")
    for day in days or listed:
        if not DATE.match(day):
            err(day, "not a YYYY-MM-DD date")
            continue
        if day not in listed:
            err("index.json", f"{day} is not listed")
        check_edition(day)

    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s).")
        return 1
    print(f"OK: {len(days or listed)} edition(s) checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
