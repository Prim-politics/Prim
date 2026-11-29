#!/usr/bin/env python3
"""Fetch daily % change for the tech heatmap (build.TECH_ELEC / TECH_SVC) into data/tech_heatmap.json.

Runs in GitHub Actions before build.py. Sources, tried in order: Yahoo Finance chart endpoint, Stooq CSV download (both public, keyless).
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

UA = {"User-Agent": "Mozilla/5.0 (compatible; PrimSiteBot/1.0; +https://prim-politics.github.io/Prim/)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def from_yahoo(t):
    res = json.loads(get(f"https://query2.finance.yahoo.com/v8/finance/chart/{t}?range=5d&interval=1d"))["chart"]["result"][0]
    closes = [c for c in res["indicators"]["quote"][0]["close"] if c is not None]
    last = res["meta"].get("regularMarketPrice") or closes[-1]
    return {"price": round(last, 2), "chg": round((last / closes[-2] - 1) * 100, 2), "src": "Yahoo"}


def from_stooq(t):
    """Stooq public CSV download: daily history, last two closes."""
    rows = get(f"https://stooq.com/q/d/l/?s={t.lower()}.us&i=d").strip().splitlines()
    data = [r.split(",") for r in rows[1:] if r.count(",") >= 4]
    close, prev = float(data[-1][4]), float(data[-2][4])
    return {"price": round(close, 2), "chg": round((close / prev - 1) * 100, 2), "src": "Stooq"}


SOURCES = [from_yahoo, from_stooq]


def fetch(ticker):
    errs = []
    for f in SOURCES:
        try:
            return f(ticker)
        except Exception as e:
            errs.append(f"{f.__name__}: {e}")
    raise RuntimeError("; ".join(errs))


def main():
    path = os.path.join(build.ROOT, "data", "tech_heatmap.json")
    data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"items": {}}
    ok = 0
    for sym, _ in build.hm_symbols():
        ticker = sym.split(":")[1]
        try:
            data["items"][sym] = fetch(ticker)
            print(sym, data["items"][sym])
            ok += 1
        except Exception as e:  # keep the old value
            print("skip", sym, e)
        time.sleep(2)
    if ok:
        data["updated"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"tech heatmap: {ok}/{len(build.hm_symbols())} symbols updated")


if __name__ == "__main__":
    main()
