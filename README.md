# Backpapers

**Published quant strategies, re-tested out of sample.**

Backpapers is a personal strategy library in the spirit of Quantpedia and Paperswithbacktest. Each strategy from a research paper gets:

- a **backtest from 2018 onward**, net of costs, re-run every weekday by our own engine on free daily data.
- an **in-sample / out-of-sample split at the paper's publication**: days before it are data the authors could have seen; only days after it count as out of sample. For papers published before 2018, the whole backtest is out of sample.
- a **live track record** kept in an append-only daily ledger that can't be backfilled.
- a **decay check**: the Sharpe ratio the paper reported next to our out-of-sample (post-publication) Sharpe.
- honesty stats: deflated Sharpe, Fama-French 5 + momentum alpha, break-even trading cost, and correlation clusters.

Everything runs on free data (Yahoo Finance, Ken French data library) and free hosting (GitHub Actions + Cloudflare Pages).

> Developers and AI assistants: start with [CLAUDE.md](CLAUDE.md), the project guide and rules.

## Quick start (Windows PowerShell)

```powershell
# Python engine
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -q      # tests
.\.venv\Scripts\python -m engine.validate strategies/<id>   # check one strategy folder (PASS/FAIL)
.\.venv\Scripts\python run.py            # download data, backtest, write results/
.\.venv\Scripts\python track.py          # append live ledger rows (run after each US close)

# AI paper ingestion (Milestone 2, uses your Claude subscription through Claude Code)
.\.venv\Scripts\python -m pipeline doctor --live     # check the setup
.\.venv\Scripts\python -m pipeline process --limit 1 # turn the best queued paper into a strategy
.\.venv\Scripts\python -m pipeline status            # what happened so far

# Website
cd site
npm install
npm run dev                              # http://localhost:4321
```

## Deploying for free

1. **GitHub:** create a repository (public repos get unlimited Actions minutes; private ones get 2,000 minutes a month, which is plenty) and push this folder:
   ```powershell
   git add -A; git commit -m "Backpapers milestone 1"
   git branch -M main
   git remote add origin https://github.com/<you>/backpapers.git
   git push -u origin main
   ```
2. **Daily tracking:** `.github/workflows/daily.yml` runs on its own schedule after each US close. Under the repo's *Settings → Actions → General*, set *Workflow permissions* to **Read and write** so it can commit the ledger. You can also trigger it by hand from the *Actions* tab ("daily" → *Run workflow*).
3. **Cloudflare Pages:** go to *Workers & Pages → Create → Pages → Connect to Git*, choose the repo, then set:
   - Framework preset: **Astro**
   - Root directory: **`site`**
   - Build command: **`npm run build`**
   - Build output directory: **`dist`**
   - Environment variable: `NODE_VERSION` = `24`

   Every push, including the daily bot commit, rebuilds the site.
4. **AI paper ingestion in GitHub Actions** (optional; you can also run it on your computer):
   - On your computer, in PowerShell from the repo folder, run `.\.venv\Scripts\python -m pipeline setup-token` and log in when the browser opens. It prints a long token. (This runs `claude setup-token` with whichever `claude` program it finds, including the one bundled with the VS Code extension.)
   - In the GitHub repo: *Settings → Secrets and variables → Actions → New repository secret*, name `CLAUDE_CODE_OAUTH_TOKEN`, paste the token. Treat it like a password.
   - Optional: a free OpenAlex key from https://openalex.org/settings/api as the secret `OPENALEX_API_KEY` (more search budget).
   - *Actions* tab → "pipeline" → *Run workflow* (start with limit 1). When you are happy with the result, uncomment the `schedule` lines in `.github/workflows/pipeline.yml` to process a few papers every day.

Milestone 1 needs no secrets. The pipeline needs only `CLAUDE_CODE_OAUTH_TOKEN`; see [pipeline/README.md](pipeline/README.md).

## Project layout

| Path | What it is |
|---|---|
| `engine/` | backtest engine, metrics, validation gate, ledger |
| `strategies/<id>/` | `meta.json` (paper, rationale, rules) + `strategy.py` (the code) |
| `results/` | generated JSON the website reads ([format](docs/RESULTS_FORMAT.md)) |
| `ledger/` | live track record, append-only |
| `site/` | Astro static website |
| `pipeline/` | Milestone 2: AI paper ingestion, `python -m pipeline` ([guide](pipeline/README.md)) |

Adding a strategy by hand: [docs/ADDING_A_STRATEGY.md](docs/ADDING_A_STRATEGY.md).

## Disclaimer
This is research software, not investment advice. Backtests are hypothetical. ETF proxies differ from the instruments in the original papers. Summaries are our own words; papers are linked, never hosted.
