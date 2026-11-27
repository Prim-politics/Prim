# Prim

Bilingual (VI/EN) daily digest of world affairs, markets and technology — https://prim-politics.github.io

- `content/posts/<slug>/` — `meta.yml`, `vi.md`, `en.md`, graphics. A post goes live when `publish_at` has passed and `hold` is false.
- `data/market/` — daily closing tables. `data/noteworthy.json` — Noteworthy list (2 stories a day, 7 days each).
- `build.py` builds the site into `_site/`; `.github/workflows/site.yml` builds and deploys on every push and daily at 06:00 UTC (13:00 GMT+7).
- Secret `GOATCOUNTER_TOKEN` (optional) lets the daily job pick the most-read stories from GoatCounter.
