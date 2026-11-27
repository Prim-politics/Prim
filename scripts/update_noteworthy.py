#!/usr/bin/env python3
"""Daily (13:00 GMT+7): add 2 stories to data/noteworthy.json.

Rule agreed with the editor:
- Each day add the 2 most-read live stories (GoatCounter, last 7 days) that are not already listed.
- Each story stays in the list for 7 days (the site hides older entries; this script prunes them).
- If GoatCounter is unavailable or a story has fewer than MIN_VIEWS views, fall back to the
  stories marked `pick: true` in that day's edition.
Needs env GOATCOUNTER_TOKEN (GitHub secret). Works without it (fallback only).
"""
import datetime as dt
import json
import os
import urllib.parse
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build  # noqa: E402

MIN_VIEWS = 10
PER_DAY = 2
API = "https://prim.goatcounter.com/api/v0"


def goat_counts(start, end):
    token = os.environ.get("GOATCOUNTER_TOKEN", "").strip()
    if not token:
        print("GoatCounter: no token, using editor picks")
        return {}
    q = urllib.parse.urlencode({"start": start.isoformat(), "end": end.isoformat(), "limit": 100})
    req = urllib.request.Request(f"{API}/stats/hits?{q}", headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
    except Exception as e:  # network/API problems must never block publishing
        print("GoatCounter error:", e)
        return {}
    counts = {}
    for h in data.get("hits", []):
        path = h.get("path", "")
        n = h.get("count") or h.get("count_unique") or 0
        parts = [x for x in path.split("/") if x]
        if parts and parts[0].lower() == build.BASE.strip("/").lower():
            parts = parts[1:]
        if parts and parts[0] == "en":
            parts = parts[1:]
        if len(parts) >= 2 and parts[0] == "posts":
            counts[parts[1]] = counts.get(parts[1], 0) + int(n)
    print("GoatCounter counts:", counts)
    return counts


def main():
    now = build.now_utc()
    today = now.astimezone(build.VN).date()
    path = os.path.join(build.ROOT, "data", "noteworthy.json")
    entries = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
    if any(e["added"] == today.isoformat() for e in entries):
        print("Already updated today")
        return
    entries = [e for e in entries if (today - dt.date.fromisoformat(e["added"])).days < 7]
    listed = {e["slug"] for e in entries}
    live = [p for p in build.load_posts() if build.is_live(p, now)]
    counts = goat_counts(today - dt.timedelta(days=7), today + dt.timedelta(days=1))
    ranked = sorted((p for p in live if p["slug"] not in listed and counts.get(p["slug"], 0) >= MIN_VIEWS),
                    key=lambda p: counts[p["slug"]], reverse=True)
    chosen = [p["slug"] for p in ranked[:PER_DAY]]
    if len(chosen) < PER_DAY and live:
        edition = max(p["edition"] for p in live)
        picks = [p for p in live if p["edition"] == edition and p.get("pick") and p["slug"] not in listed and p["slug"] not in chosen]
        picks += [p for p in sorted(live, key=lambda p: (p["edition"] != edition, p.get("rank", 99)))
                  if p["type"] == "article" and p["slug"] not in listed and p["slug"] not in chosen and p not in picks]
        chosen += [p["slug"] for p in picks[:PER_DAY - len(chosen)]]
    entries += [{"slug": s, "added": today.isoformat()} for s in chosen]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
    print("Added:", chosen)


if __name__ == "__main__":
    main()
