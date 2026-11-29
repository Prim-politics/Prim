#!/usr/bin/env python3
"""Fetch daily % change for the tech heatmap (build.TECH_ELEC / TECH_SVC) into data/tech_heatmap.json.

Runs in GitHub Actions before build.py. Source: Yahoo Finance chart endpoint (no key).
If a symbol cannot be fetched, its previous value is kept, so the page never breaks.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build  # noqa: E402

URL = "https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=5d&interval=1d"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def fetch(ticker):
    req = urllib.request.Request(URL.format(t=ticker), headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        res = json.load(r)["chart"]["result"][0]
    closes = [c for c in res["indicators"]["quote"][0]["close"] if c is not None]
    if len(closes) < 2:
        raise ValueError("not enough data")
    meta = res["meta"]
    last = meta.get("regularMarketPrice") or closes[-1]
    prev = closes[-2]
    ts = meta.get("regularMarketTime")
    when = dt.datetime.fromtimestamp(ts, dt.timezone.utc).isoformat() if ts else None
    return {"price": round(last, 2), "chg": round((last / prev - 1) * 100, 2), "time": when}


def main():
    path = os.path.join(build.ROOT, "data", "tech_heatmap.json")
    data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"items": {}}
    ok = 0
    for sym, _ in build.TECH_ELEC + build.TECH_SVC:
        ticker = sym.split(":")[1]
        try:
            data["items"][sym] = fetch(ticker)
            ok += 1
        except Exception as e:  # keep the old value
            print("skip", sym, e)
        time.sleep(0.3)
    if ok:
        data["updated"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"tech heatmap: {ok}/{len(build.TECH_ELEC) + len(build.TECH_SVC)} symbols updated")


if __name__ == "__main__":
    main()
