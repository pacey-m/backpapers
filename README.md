# Backpapers

**Published quant strategies, re-tested out of sample.**

Backpapers is a personal strategy library in the spirit of Quantpedia and Paperswithbacktest. Each strategy from a research paper gets:

- a **backtest from 2018 onward**, net of costs, brought up to date every day by our own engine.
- an **in-sample / out-of-sample split at the paper's publication**: days before it are data the authors could have seen; only days after it count as out of sample. For papers published before 2018, the whole backtest is out of sample.
- a **live track record** kept in an append-only daily ledger that can't be backfilled.
- a **decay check**: the Sharpe ratio the paper reported (marked when only the AI noted it) next to our out-of-sample (post-publication) Sharpe.
- honesty stats: deflated Sharpe, Fama-French 5 + momentum alpha, break-even trading cost, and correlation clusters.

Everything runs on free data (only the futures prices are bought, about $0.03 a day) and free hosting (GitHub Actions + Cloudflare).

## How it works

```
 every night                      every 2 hours, if anything is new                 at once
┌──────────────────────┐        ┌────────────────────────────────────────┐       ┌──────────────┐
│ COLLECT              │ prices │ DAILY                                  │ data  │ WEBSITE      │
│ backpapers-data      ├───────►│ 1 plan: anything new? if not, stop     ├──────►│ Cloudflare   │
│ (private repo)       │        │ 2 ten machines: a tenth of the library │       │ builds the   │
│ downloads every price│        │   each, only the new days              │       │ pages        │
└──────────────────────┘        │ 3 merge: live records + results        │       └──────────────┘
                                └────────────────▲───────────────────────┘
┌──────────────────────┐ new strategies          │
│ PIPELINE  every day  ├─────────────────────────┘
│ reads papers, writes │
│ strategies/          │
└──────────────────────┘
```

Each box does one job and can fail without stopping the others: if a price source is down, the strategies that need it wait at their last complete day; if one of the ten machines fails, the next run carries on; if the AI reaches its usage limit, everything else goes on.

> Developers and AI assistants: start with [CLAUDE.md](CLAUDE.md), the project guide and rules.

## Quick start (Windows PowerShell)

```powershell
# Python engine
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -q      # tests
.\.venv\Scripts\python -m engine.validate strategies/<id>   # check one strategy folder (PASS/FAIL)
.\.venv\Scripts\python run.py            # backtest, write results/ (prices from ..\backpapers-data, the rest is downloaded)
.\.venv\Scripts\python track.py          # append live ledger rows, then write results/ (GitHub does this)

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

1. **GitHub:** create a repository (public repos get unlimited Actions minutes; private ones get 2,000 minutes a month, too few for the ten parallel machines) and push this folder:
   ```powershell
   git add -A; git commit -m "Backpapers milestone 1"
   git branch -M main
   git remote add origin https://github.com/<you>/backpapers.git
   git push -u origin main
   ```
2. **Daily run:** `.github/workflows/daily.yml` looks every two hours whether there are new prices, strategies or code, and stops within a minute if not. Otherwise ten machines update the backtests and the live records, and the results go to the branch `live`. It reads the prices from the private repo `backpapers-data` (secret `VAULT_SSH_KEY`, see 8). Under the repo's *Settings → Actions → General*, set *Workflow permissions* to **Read and write** so it can commit the ledger. You can also trigger it by hand from the *Actions* tab ("daily" → *Run workflow*).
3. **Cloudflare:** go to *Workers & Pages → Create*, connect the GitHub repo, then set:
   - Path (under *Advanced settings*): **`site`**
   - Production branch: **`live`** (the website's code and the latest results, replaced by every daily run)
   - Build command: **`npm run build`**
   - Deploy command: **`npx wrangler deploy`** (the default; it reads `site/wrangler.jsonc`, which serves `dist/`)
   - Variable: `NODE_VERSION` = `24`

   If your account still shows the older *Pages* form instead: preset **Astro**, root directory `site`, build command `npm run build`, output directory `dist`, same variable.

   Every daily run replaces the branch `live`, which rebuilds the site.

   Once a day `.github/workflows/health.yml` checks that none of this has quietly stopped, and fails (GitHub sends an email) if it has. See [docs/MAINTENANCE.md](docs/MAINTENANCE.md).
4. **AI paper ingestion** runs on GitHub Actions once a day (`.github/workflows/pipeline.yml`: every new paper, then the backlog; see [pipeline/README.md](pipeline/README.md#the-schedule-github-actions)). The repo is public, so the minutes are free. It needs one secret:
   - On your computer, in PowerShell from the repo folder, run `.\.venv\Scripts\python -m pipeline setup-token` and log in when the browser opens. It prints a long token. (This runs `claude setup-token` with whichever `claude` program it finds, including the one bundled with the VS Code extension.)
   - In the GitHub repo: *Settings → Secrets and variables → Actions → New repository secret*, name `CLAUDE_CODE_OAUTH_TOKEN`, paste the token. Treat it like a password.
   - Optional: a free OpenAlex key from https://openalex.org/settings/api as the secret `OPENALEX_API_KEY` (more search budget).
   - Optional: the repository *variable* `BACKLOG_PER_RUN` (default 100; `0` = new papers only).
   - *Actions* tab → "pipeline" → *Run workflow* starts a run now. `pipeline/queue/papers.csv` lists every paper processed, with authors and outcome; a paper is never processed twice.

5. **Alpaca data (free)**, needed for intraday stock and ETF strategies (`rebalance` "I") and for stock strategies on the S&P 500 universe (`"SP500"`, whose daily prices, delisted stocks included, come from Alpaca; crypto and forex need no keys, see below):
   - Log in at https://app.alpaca.markets, switch to the **Paper** account, and on its home page generate API keys (*API Keys → Generate New Keys*). Paper keys are enough for market data and can't touch real money.
   - Add two secrets, `APCA_API_KEY_ID` (the key) and `APCA_API_SECRET_KEY` (the secret), in **both** repos: `backpapers-data` (the nightly collection) and this one (prices of instruments a new strategy has just introduced).
   - On your computer, create a file named `.env` in the repo folder (it is gitignored, so it is never committed) with two lines: `APCA_API_KEY_ID=...` and `APCA_API_SECRET_KEY=...`. See `.env.example`.
   - Without keys everything else still runs; intraday and S&P 500 papers wait in the queue as "deferred" until the keys exist. The nightly collection keeps the S&P 500 members' prices in the vault, so no run downloads them again.

6. **Crypto** needs no setup. Strategies on crypto pairs (`BTC-USD`, `ETH-USD`, ...) run on a 24/7 calendar (every UTC day) with Yahoo daily closes, and intraday crypto strategies use Coinbase's free 1-minute candles (BTC, ETH and LTC, no account or keys). The full history is in the data vault. See [docs/ADDING_A_STRATEGY.md](docs/ADDING_A_STRATEGY.md#crypto-strategies).

7. **Forex** needs no setup. Strategies on G10 currency pairs (`EUR_USD`, `USD_JPY`, ...) run on a 24/5 calendar (every weekday) with the ECB's daily reference rates, and each position earns or pays the interest-rate difference (rates from FRED). There are no intraday forex strategies: no free source has complete 1-minute currency prices. See [docs/ADDING_A_STRATEGY.md](docs/ADDING_A_STRATEGY.md#forex-strategies).

8. **The data vault** (private repo `backpapers-data`, folder next to this one) holds every price the library uses. Its `collect` workflow brings it up to date each night; backtests only read it. This repo's workflows read it with the secret `VAULT_SSH_KEY`: the private half of a read-only deploy key of `backpapers-data` (steps in the vault's README).

   **Futures** (`ES=F`, `CL=F`, `ZN=F`, ...: 41 CME markets) use CME settlement prices bought from Databento, which are licensed and so live only in the private data vault (repo `backpapers-data`, folder next to this one; see its README). The vault's `collect` workflow buys each day's new settlements (the daily top-up, on since 2026-12-16; it needs the secret `DATABENTO_API_KEY` in `backpapers-data`, and the variable `FUTURES_BUY = no` there turns it off). Futures run through the vault's last date; new futures strategies' live records start on the day they are added. Without it, futures strategies fail `data_coverage` and futures papers get ETF proxies. See [docs/ADDING_A_STRATEGY.md](docs/ADDING_A_STRATEGY.md#futures-strategies).

Milestone 1 needs no secrets. The pipeline needs `CLAUDE_CODE_OAUTH_TOKEN`, plus the Alpaca keys for intraday and S&P 500 strategies; see [pipeline/README.md](pipeline/README.md).

## Project layout

| Path | What it is |
|---|---|
| `engine/` | backtest engine, metrics, validation gate, ledger |
| `strategies/<id>/` | `meta.json` (paper, rationale, rules) + `strategy.py` (the code) |
| `results/` | generated JSON the website reads ([format](docs/RESULTS_FORMAT.md)); published on the branch `live` |
| `ledger/` | live track record, append-only |
| `site/` | Astro static website |
| `pipeline/` | Milestone 2: AI paper ingestion, `python -m pipeline` ([guide](pipeline/README.md)) |

Adding a strategy by hand: [docs/ADDING_A_STRATEGY.md](docs/ADDING_A_STRATEGY.md).

## Disclaimer
This is research software, not investment advice. Backtests are hypothetical. ETF proxies differ from the instruments in the original papers. Summaries are our own words; papers are linked, never hosted.
