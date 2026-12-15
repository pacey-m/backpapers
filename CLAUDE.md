# Backpapers: project guide

Backpapers is a personal library of quantitative trading strategies taken from published research, in the spirit of Quantpedia and Paperswithbacktest. Every strategy gets:
- an honest backtest from 2018-01-01 onward, net of costs,
- a live track record kept in an append-only ledger, so it can't be backfilled, and
- a comparison of the Sharpe ratio the paper reported with the out-of-sample Sharpe.

**In sample vs out of sample** is split at the paper's publication: out of sample starts on 1 January of the year after `meta.paper.year` (`engine/metrics.py: publication_cutoff`). `OOS_START` (2018-01-01) is only the start of the reported backtest. For papers published before 2018, the whole backtest is out of sample. `oos_sharpe` and the decay delta use the post-publication part only.

Everything runs on free data and free hosting.

**Status:** Milestone 1 is done: the engine, seed strategies, live ledger and static website. Milestone 2 (AI paper ingestion) is built: `python -m pipeline` discovers papers, has Claude (headless Claude Code CLI) write `meta.json` + `strategy.py`, validates and publishes them. See [pipeline/README.md](pipeline/README.md). It is live: `.github/workflows/pipeline.yml` runs `python -m pipeline cycle` every hour on GitHub Actions (the repo is public, so minutes are unlimited), processing every new paper and then the backlog with whatever Claude usage is left. The site is deployed on Cloudflare (Workers static assets, `site/wrangler.jsonc`). `pipeline/queue/papers.csv` is the readable register of every paper processed. Milestone 3 (data) is partly built: intraday strategies (`rebalance` "I") on US stocks and ETFs with Alpaca's free 1-minute data (`engine/alpaca.py`, `engine/intraday.py`; keys `APCA_API_KEY_ID` / `APCA_API_SECRET_KEY` in `.env` and GitHub secrets). Crypto is built (2026-12-04): strategies on crypto pairs (`BTC-USD`, ...) run on a 24/7 calendar (every UTC day, `engine/calendar.py`), daily on Yahoo closes and intraday on Coinbase's free 1-minute candles (`engine/coinbase.py`, no keys), annualised with 365 and compared with `btc-buy-hold`. Forex is built (2026-12-04): G10 currency pairs written `EUR_USD` run on a 24/5 calendar (every weekday), daily on the ECB's reference rates with the rollover (interest-rate difference, FRED rates) credited each session (`engine/forex.py`), intraday on Dukascopy's free 1-minute bars (`engine/dukascopy.py`, no keys), annualised with 260 and compared with `fx-dollar-basket`. Survivorship-free stocks are built (2026-12-04): `"SP500"` in a universe trades the S&P 500's point-in-time members, delisted ones included (`engine/universe.py`; membership from a public history plus Wikipedia, prices from Alpaca). Futures are built (2026-12-07, owner's request): strategies on futures written like Yahoo's continuous tickers (`ES=F` front contract, `ES2=F` / `ES3=F` the next ones; 41 CME markets in `config.FUTURES_ROOTS`) run on the futures calendar (NYSE sessions) with CME settlement prices from Databento (`engine/futures.py`): contracts rolled on open interest, back-adjusted, roll yield as `ctx.carry`, each roll costing 2 x `FUTURES_COST_BPS`. The owner bought the history (2012-01-01 to 2026-12-05, OHLCV-1d + statistics, definition skipped as it doesn't change backtest results). The data lives ONLY in the owner's private data vault (`backpapers-data`, folder next to this repo; `config.FUTURES_DATA_DIR`, env `BACKPAPERS_FUTURES_DIR`), never in this repo or `data/cache/`. The GitHub workflows check the vault out only when the secret `VAULT_SSH_KEY` exists (private half of a read-only deploy key of `backpapers-data`; steps in the vault's README); without it futures strategies fail `data_coverage` and the AI pipeline is not told about futures (it uses ETF proxies, as before). The vault's daily Databento top-up (`python -m vault futures update`, run by the vault's `collect` workflow) costs money and stays OFF until the owner gives the go; the go is one switch, the vault repo's variable `FUTURES_BUY = yes`. While it is off the futures market ends on the vault's last date (`futures.last_date`), and the ledger registers new strategies and versions after the clock's last session (`MarketData.clock_end`), so nothing is credited with sessions before it existed; the top-up later catches up 45 days per run. The free Yahoo collector in `archive/futures-collector/` stays archived.

## Layout
```
engine/        Python engine (pure pandas/numpy)
  config.py      global settings: OOS_START, EXEC_LAG, costs, leverage limit. Change settings only here.
  interface.py   BaseStrategy + Context: the contract every strategy implements
  data.py        price / Fama-French download + cache (data/cache/, gitignored)
  alpaca.py      Alpaca 1-minute + daily bars (raw minutes cached, adjusted per session from daily factors)
  coinbase.py    Coinbase 1-minute crypto candles (free, no keys; cached per month, resumable)
  forex.py       currency pairs: ECB daily reference rates, FRED short rates -> rollover carry
  dukascopy.py   Dukascopy 1-minute forex candles (free, no keys; one kept-alive connection, resumable)
  universe.py    index universes ("SP500"): point-in-time members + Alpaca adjusted daily closes
  futures.py     futures ("ES=F"): continuous contracts from the private vault's CME settlements, OI rolls, roll yield
  intraday.py    intraday strategies ("I"): minute grid, bars, timed decisions, 1-minute fill lag
  calendar.py    calendars: NYSE sessions, every UTC day (crypto), every weekday (forex); month/week-end flags
  backtest.py    simulation: 1-session lag, drifting holdings, costs; idle cash earns nothing
  metrics.py     stats: Sharpe, drawdown, deflated Sharpe, factor regression, decay
  validate.py    gate for (AI-written) strategy code: imports, schema, leverage, determinism (also a CLI)
  ledger.py      append-only live track record, simulated forward from the last recorded holdings
  loader.py      discovers strategies/<id>/ folders
  report.py      writes results/*.json (format in docs/RESULTS_FORMAT.md)
strategies/<id>/ meta.json (schema: schemas/meta.schema.json) + strategy.py
results/       generated by run.py and read by the site. Committed so the site can build anywhere.
ledger/        live track record: registry.json + <id>.csv. Committed. NEVER edit rows by hand.
site/          Astro static website. Reads ../results at build time.
tests/         pytest
pipeline/      Milestone 2: AI paper ingestion (python -m pipeline)
  settings.py    pipeline settings: model, daily limit, repair rounds, sources, timeouts
  discover.py    arXiv + OpenAlex + SSRN (Crossref metadata) -> queue/candidates.jsonl (no AI)
  extract.py     paper -> meta.json draft (Claude, prompts/extract.md)
  coder.py       meta.json -> strategy.py, validated in a child process (Claude, prompts/code.md)
  process.py     batch: extract, code, gate (run.py --only + tests), publish, review notes
  cycle.py       the scheduled run (GitHub Actions, hourly): pull, discover, every new paper in batches, backlog, push
  local_setup.ps1  fallback: the same cycle from Windows Task Scheduler in a separate clone (task now disabled)
  server_setup.sh  fallback: the same on a Linux server (Oracle Cloud): deploy key, clone, uv venv, Claude Code, hourly cron
  queue/         seen / candidates / runs / human_reviews .jsonl, append-only. Committed.
  review/        <id>.md review notes; failed/<id>/ failed attempts (never in strategies/)
docs/          RESULTS_FORMAT.md (engine to site contract), ADDING_A_STRATEGY.md
archive/       shelved work, not used by anything: futures-collector/ (free Yahoo futures prices, on hold; Databento replaced it)
run.py         backtest every strategy and write results/
track.py       append today's live ledger rows, then rerun run.py
```

## Commands (Windows PowerShell, from the repo root)
```
python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt   # first time only
.\.venv\Scripts\python -m pytest -q          # tests (offline, synthetic data)
.\.venv\Scripts\python -m engine.validate strategies/<id> [--json]   # validation checks only, PASS/FAIL, exit 0/1
.\.venv\Scripts\python run.py                # backtest everything and write results/
.\.venv\Scripts\python run.py --only <id>    # DRY RUN: validate + backtest one strategy, print checks, write nothing; exit 1 unless validation passed
.\.venv\Scripts\python track.py              # daily: append ledger rows, then rebuild results
cd site; npm install; npm run dev            # site at http://localhost:4321
cd site; npm run build                       # static site in site/dist (npm run build:fixtures: synthetic data)
cd site; npm run fixtures                    # regenerate site/fixtures after changing any meta.json (CI checks)
.\.venv\Scripts\python -m pipeline doctor [--live]    # check the AI pipeline setup (--live: one tiny Claude call)
.\.venv\Scripts\python -m pipeline discover [--backfill]   # find papers (no AI)
.\.venv\Scripts\python -m pipeline process --limit 1  # Claude: extract + code + validate + publish the best queued paper
.\.venv\Scripts\python -m pipeline cycle [--backlog N] [--max-minutes M]   # the scheduled run (pull, discover, all new papers, backlog, push); GitHub Actions runs it hourly
.\.venv\Scripts\python -m pipeline status             # funnel metrics
```
On Linux and in CI, use `python` and `pip` instead of the `.venv\Scripts\` paths.

## Rules that must not be broken
1. **No returns before 2018-01-01 are ever reported.** Warm-up data before then is only for signals.
2. **No look-ahead.** Strategies receive prices up to and including the decision date. Trades execute one session later (`EXEC_LAG`). Intraday strategies see only bars completed by the decision time and fill one minute later (`INTRADAY_EXEC_LAG_MIN`); a "close" decision fills at the next open (crypto and forex never close overnight, so there it fills one minute into the next session). Interest rates (forex carry) and index membership are used only from when they were known.
3. **Ledger rows are append-only.** Never recompute, edit or delete rows in `ledger/*.csv`. A change to a live strategy's code hash or settings (cost, exec lag, borrow spread, cash rate `RISK_FREE_TICKER`) starts a new `version` in `ledger/registry.json` from the session after the run that sees it; a new version is never credited with an already-closed session. Details: docs/RESULTS_FORMAT.md, `ledger/` section.
4. **Never present AI-generated code as a verified replication.** `meta.verified` is true only after a human checks the code against the paper.
5. **Copyright:** summaries and rationale are written in our own words. Link to papers and never host PDFs. Don't scrape SSRN.
6. Reported paper statistics (`meta.paper.reported`) stay `null` unless checked against the paper, with `source_note` saying where they came from.

## Owner's decisions (keep unless the owner changes them)
- **In sample / out of sample** is split at the paper's publication (see the top of this file).
- **Idle cash earns nothing** (`config.RISK_FREE_TICKER = None`). Interest on cash is the owner's own overlay, not part of a strategy. Returns come from positions only; Sharpe is mean ÷ volatility with no risk-free rate subtracted; borrowing costs `BORROW_SPREAD_BPS`. Strategy texts must never say cash earns the T-bill rate.
- **Volume over caution:** derive a testable strategy from every paper that allows one, including abstract-only papers (documented assumptions, `confidence: low`) and ETF proxies. Multi-strategy papers yield up to `MAX_VARIANTS_PER_PAPER` extra entries, and the **goal of extra entries is uncorrelated returns**: a different signal family, asset class or horizon from the main entry, never near-copies of one idea on one asset (owner's decision, 2026-12-04; told to Claude in `prompts/extract.md` and `extract.py`).
- **Active over passive:** the owner wants strategies that trade on a signal (reversal, momentum, trend, carry, calendar effects, long-short spreads), not allocation or rotation schemes ("investing with extra steps"). `discover.style_score` ranks the queue this way and the extract prompt prefers the active rule.
- **Data:** Yahoo daily closes for daily strategies (crypto pairs included); ECB reference rates + FRED short rates for daily forex; Alpaca free daily closes for the S&P 500 universe (delisted stocks included); Alpaca free 1-minute bars (US stocks/ETFs, from 2016), Coinbase free 1-minute candles (BTC/ETH/LTC, from 2017-12) and Dukascopy free 1-minute candles (G10 pairs, from 2017-12) for intraday strategies. All of it is free and downloaded on demand into the gitignored `data/cache/`, so it is never committed. Futures are the exception (2026-12-07): CME data bought from Databento, kept in the owner's private data vault (`backpapers-data`, folder next to this one) and read from there by `engine/futures.py`; licensed data, so never copied into this repo, `data/cache/`, logs or the site (strategy results only). The vault also collects Coinbase candles as a personal archive. **Never buy data (Databento or other) without the owner's explicit go**; the vault's top-up checks every quote (`vault/settings.py` limits) and is off by default.
- **Futures settings** (`config.py`, built 2026-12-07 at the owner's request): NYSE sessions (252 a year), 3 bps per unit traded, each roll pays it twice on the position, no borrow rate on leverage or shorts (futures returns are excess returns; margin is idle cash and earns nothing), benchmark `spy-buy-hold`. Prices: CME settlement, else the daily bar's close only where the statistics don't reach yet. Contract 1 = most open interest (previous session's, as published) among the nearest `FUTURES_ROLL_CANDIDATES` (4) months with real open interest (at least 5% of the largest), never rolling back while it trades; this gives each market's active cycle (ES 4 rolls a year, GC 5, CL ~11). A settlement of exactly 0 means none. A universe is all futures or none; daily only.
- **Forex settings** (`config.py`, built 2026-12-04 at the owner's request): G10 currencies only, 2 bps per unit traded, the rollover credited daily with a 1% a year broker markup on gross exposure, positions need no cash (gross exposure = leverage), benchmark `fx-dollar-basket`. A universe is all currency pairs or none. Yahoo `EURUSD=X` rates stay NYSE signals.
- **S&P 500 universe** (built 2026-12-04 at the owner's request): point-in-time membership, stocks that leave the index are sold at the next decision, a delisted holding is closed at its last price. Never use a hand-picked list of today's stocks for a cross-sectional stock strategy.
- **Crypto settings** (`config.py`, decided 2026-12-04 when crypto was built): 365 days a year, 25 bps per unit traded, 10% a year borrow on leverage and on shorts, benchmark `btc-buy-hold`. A universe is all crypto pairs or none.
- **Late start** (owner's request, 2026-12-04): a daily strategy with an instrument that started trading after 2018 (a coin listed in 2020, a young ETF) starts its backtest once every instrument has a full warm-up window, instead of failing (`engine/backtest.py: report_start`). It needs at least `config.MIN_BACKTEST_YEARS` (3) years of backtest, and its benchmark is compared over the same dates. It never reports anything before 2018 (rule 1).
- **Every new paper first, then the backlog** (owner's decisions, 2026-12-06): the scheduled runs process every new paper before any old one. The owner cares about the end result: no new paper with a testable strategy may slip through (2026-12-06). A Claude error that is not the paper's fault (usage limit, login) never counts toward `MAX_ERRORS_PER_CANDIDATE` (`process.counts_as_error`). So "new" means published at most 30 days before discovery found it (`pipeline/settings.py NEW_PAPERS_DAYS`; OpenAlex lists journal papers weeks late), fixed at discovery, so a paper stays new until processed even if the computer was off or the usage limit hit; discovery looks back 35 days (`DISCOVER_DAYS`); a failed paper is retried once a week later (`FAILED_RETRY_DAYS`). The backlog (about 2,300 papers, mostly from the one-off backfill) is processed after the new papers, as the owner asked on 2026-12-06: each scheduled run takes up to the repository variable `BACKLOG_PER_RUN` (default 100, i.e. as many as fit) backlog papers once no new paper is waiting. Setting it to 0 means new papers only. **Pre-2010 classics** (owner's decision, 2026-12-13): `pipeline/classics.csv` (the older papers behind Open Source Asset Pricing's stock signals, plus hand-picked classics such as calendar effects, technical rules, carry and pairs) were queued once with `python -m pipeline classics`; they are processed LAST, after every new paper and the whole 2010-2025 backlog (`process.pending`). **Models per step** (owner's decision, 2026-12-13, "Sonnet or Opus"): extract with Sonnet (`settings.EXTRACT_MODEL`), code with Opus (`settings.MODEL`).
- **Pipeline runs on GitHub Actions** (owner's decision, 2026-12-06): the owner made the repo public, so Actions minutes are unlimited and no computer has to stay on. `pipeline.yml` runs `cycle` every hour, starting no paper after 270 minutes and pushed by 325 (`--finish-minutes`: the results rebuild is cut short to fit, because the job is killed at 350 minutes and its last batch lost, as happened 2026-12-14; concurrency allows one run at a time). It stops cleanly at the Claude usage limit, and the next hourly run carries on. GitHub starts scheduled runs late or skips some (in practice a few runs a day); the owner does NOT want the runs made continuous or more frequent (2026-12-08). The Windows task ("Backpapers pipeline") was removed on 2026-12-08. `local_setup.ps1` and `server_setup.sh` (Oracle Cloud) stay as fallbacks. Never run the pipeline in two places at once.
- **Unattended** (owner's decision, 2026-12-08): nothing runs on the owner's computer; everything runs on GitHub Actions (this repo, and the private vault's `collect` workflow) and Cloudflare, and the site must keep working without maintenance. A run fails (GitHub then emails the owner) only when a person is needed. Known person-only items: the `CLAUDE_CODE_OAUTH_TOKEN` secret lasts one year (made about 2026-12-06; renew with `python -m pipeline setup-token`; the pipeline fails loudly when Claude refuses every call for a reason other than the usage limit), and the futures top-up's go. Keep it scaling: the publish gate and the scheduled runs test only what changed (`BACKPAPERS_TEST_ONLY` in `tests/test_strategies.py`; CI tests the whole library); run.py and track.py reuse unchanged backtests (same code, meta, engine and data: `report.run_library`, `data/runs-cache/`, carried between workflow runs by actions/cache) and run the rest in `config.RUN_WORKERS` processes; the portfolio page's returns are served in files of 100 strategies (`site/src/pages/data/returns/`; Cloudflare refuses files over 25 MiB). Memory: the market data (intraday minute bars) runs to gigabytes, so parallel workers are forked on Linux and share it (`report._run_many`); the workflows add 8 GB swap, the pipeline uses 2 workers and its Cycle step annotates the run with the lowest free memory and disk it saw (runs died 2026-12-09..13 with "runner lost communication"). A failed minute-data download is not the paper's fault: retried after `DATA_RETRY_DAYS`, at most `MAX_DATA_ERRORS` times.
- **Sources** (owner's request, 2026-12-06): arXiv q-fin, OpenAlex (Finance subfield, strategy queries) and SSRN, whose titles and abstracts come from Crossref (SSRN registers every paper there; OpenAlex lists ~10% of them). SSRN is never scraped and its PDFs never downloaded (rule 5), so SSRN papers are processed from the abstract. SSRN, arXiv and top journals (`settings.TOP_JOURNALS`) are ranked first.
- **Entry/exit strategies are supported:** `weights()` may return `None` ("no change") overall or per ticker, and `ctx` carries `holdings`, `entry_date`, `entry_price` and `sessions_held()`. Stops are close-based for daily strategies and checked at each decision time for intraday ones.
- **Intraday papers wait for keys:** without Alpaca keys an intraday paper is recorded as `deferred` (not failed) and is queued again once keys exist.
- **Small capital:** the owner trades with about $2k now, possibly $10k+ later. Prefer strategies and data that work at that size (ETFs and stocks with fractional shares); note capital needs when relevant.

## Conventions
- Strategy id: `<short-name>-<first-author>-<year>`, lowercase with hyphens. The folder name equals `meta.id`.
- `meta.instruments` must equal `Strategy.universe`. `meta.rules` must describe exactly what `strategy.py` does.
- Python: type hints, docstrings on public functions, no new heavy dependencies (vectorbt and the like). Keep the engine readable.
- The site has no UI framework: Astro components, plain CSS and small vanilla scripts. Chart.js is used for charts.
- Site design: serif typography (Source Serif 4; IBM Plex Mono for numbers and code), black, white and one blue (`#1f3a93`). **No rounded corners, gradients or shadows.** Keep it functional, like an academic journal.

## Adding a strategy by hand
See [docs/ADDING_A_STRATEGY.md](docs/ADDING_A_STRATEGY.md). Short version: create `strategies/<id>/meta.json` + `strategy.py`, run `python -m engine.validate strategies/<id>` until every check passes, check the stats with `python run.py --only <id>`, then run `python track.py` to register it for live tracking.

## Daily automation
`.github/workflows/daily.yml` runs `track.py` after the US close on weekdays and commits `ledger/` and `results/`. A strategy's live record starts only when a `track.py` run registers it, and GitHub starts scheduled runs hours late or skips them (2026-12-08: 127 new strategies waited days), so the pipeline also starts `daily.yml` after every push that brought new strategies (`cycle.start_tracking`, `gh workflow run` with `actions: write`), and a person's push to `strategies/` starts it too. Extra runs are harmless (`track.py` is idempotent). `.github/workflows/pipeline.yml` runs the AI pipeline (`python -m pipeline cycle`) every hour with the `CLAUDE_CODE_OAUTH_TOKEN` secret (logs in the Actions run). Each batch commits `strategies/`, `results/`, `site/fixtures/` and `pipeline/queue|review/` (never `ledger/`) and pushes. Cloudflare rebuilds `site/` on every push (build `npm run build`, path `site`, deploy `npx wrangler deploy` with `site/wrangler.jsonc`). See the README for deployment steps.

## Pipeline rules
- AI output never lands in `strategies/` unless it passed `engine.validate` and the publish gate. Failed attempts go to `pipeline/review/failed/<id>/`, because the test suite imports every `strategies/*/strategy.py`.
- The pipeline forces `origin: "ai-generated"`, `verified: false`, `citation_verified: false`, and keeps `paper.reported` null (the AI's figures go to `pipeline/review/<id>.md`) unless `settings.ALLOW_AI_REPORTED_STATS` is on.
- Generated code runs only in child processes without secrets (`pipeline/settings.py` `SECRET_ENV_VARS`). Claude runs with all tools disabled.
- Never send personal details (name, email) to arXiv, OpenAlex or any other API.
