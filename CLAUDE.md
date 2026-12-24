# Backpapers: project guide

Backpapers is a personal library of quantitative trading strategies taken from published research, in the spirit of Quantpedia and Paperswithbacktest. Every strategy gets:
- an honest backtest from 2018-01-01 onward, net of costs,
- a live track record kept in an append-only ledger, so it can't be backfilled, and
- a comparison of the Sharpe ratio the paper reported with the out-of-sample Sharpe.

**In sample vs out of sample** is split at the paper's publication: out of sample starts on 1 January of the year after `meta.paper.year` (`engine/metrics.py: publication_cutoff`). `OOS_START` (2018-01-01) is only the start of the reported backtest. For papers published before 2018, the whole backtest is out of sample. `oos_sharpe` and the decay delta use the post-publication part only.

Everything runs on free data and free hosting.

**How the backend works** (rebuilt 2026-12-24 at the owner's request; one job per box, each can fail alone):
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
│ PIPELINE  every hour ├─────────────────────────┘
│ reads papers, writes │
│ strategies/          │
└──────────────────────┘
```
**Status:** Milestone 1 is done: the engine, seed strategies, live ledger and static website. Milestone 2 (AI paper ingestion) is built: `python -m pipeline` discovers papers, has Claude (headless Claude Code CLI) write `meta.json` + `strategy.py`, validates and publishes them. See [pipeline/README.md](pipeline/README.md). It is live: `.github/workflows/pipeline.yml` runs `python -m pipeline cycle` every hour on GitHub Actions (the repo is public, so minutes are unlimited), processing every new paper and then the backlog with whatever Claude usage is left. The site is deployed on Cloudflare (Workers static assets, `site/wrangler.jsonc`). `pipeline/queue/papers.csv` is the readable register of every paper processed. Milestone 3 (data) is partly built: intraday strategies (`rebalance` "I") on US stocks and ETFs with Alpaca's free 1-minute data (`engine/alpaca.py`, `engine/intraday.py`; keys `APCA_API_KEY_ID` / `APCA_API_SECRET_KEY` in `.env` and GitHub secrets). Crypto is built (2026-12-04): strategies on crypto pairs (`BTC-USD`, ...) run on a 24/7 calendar (every UTC day, `engine/calendar.py`), daily on Yahoo closes and intraday on Coinbase's free 1-minute candles (`engine/coinbase.py`, no keys), annualised with 365 and compared with `btc-buy-hold`. Forex is built (2026-12-04): G10 currency pairs written `EUR_USD` run on a 24/5 calendar (every weekday), daily on the ECB's reference rates with the rollover (interest-rate difference, FRED rates) credited each session (`engine/forex.py`), intraday on Dukascopy's free 1-minute bars (`engine/dukascopy.py`, no keys), annualised with 260 and compared with `fx-dollar-basket`. Survivorship-free stocks are built (2026-12-04): `"SP500"` in a universe trades the S&P 500's point-in-time members, delisted ones included (`engine/universe.py`; membership from a public history plus Wikipedia, prices from Alpaca). Futures are built (2026-12-07, owner's request): strategies on futures written like Yahoo's continuous tickers (`ES=F` front contract, `ES2=F` / `ES3=F` the next ones; 41 CME markets in `config.FUTURES_ROOTS`) run on the futures calendar (NYSE sessions) with CME settlement prices from Databento (`engine/futures.py`): contracts rolled on open interest, back-adjusted, roll yield as `ctx.carry`, each roll costing 2 x `FUTURES_COST_BPS`. The owner bought the history (2012-01-01 to 2026-12-05, OHLCV-1d + statistics, definition skipped as it doesn't change backtest results). The data lives ONLY in the owner's private data vault (`backpapers-data`, folder next to this repo; `config.FUTURES_DATA_DIR`, env `BACKPAPERS_FUTURES_DIR`), never in this repo or `data/cache/`. The GitHub workflows check the vault out with the secret `VAULT_SSH_KEY` (private half of a read-only deploy key of `backpapers-data`; steps in the vault's README); they cannot run without it. The vault's daily Databento top-up (`python -m vault futures update`, run by the vault's `collect` workflow) costs money and is ON since the owner's go (2026-12-16; bought through 2026-12-14 that day, about $0.09). It needs the vault repo's secret `DATABENTO_API_KEY` (without it the collect run fails, so the owner is emailed); the vault's variable `FUTURES_BUY = no` switches it off. The futures market ends on the vault's last date (`futures.last_date`), and the ledger registers new strategies and versions after the clock's last session (`MarketData.clock_end`), so nothing is credited with sessions before it existed; after a pause the top-up catches up 45 days per run. The free Yahoo collector in `archive/futures-collector/` stays archived.

## Layout
```
engine/        Python engine (pure pandas/numpy)
  config.py      global settings: OOS_START, EXEC_LAG, costs, leverage limit. Change settings only here.
  interface.py   BaseStrategy + Context: the contract every strategy implements
  collect.py     the nightly download of every price into the data vault (run there); status.json says how far each market is complete
  store.py       where market data lives: the vault first, data/cache/ (gitignored) for what it does not have yet
  data.py        load_market / prefetch: market data for a set of strategies, from the store
  download.py    what is missing in the store -> the right source; web.py: HTTP with retries
  yahoo.py       daily closes and index levels (dividends and splits), Fama-French in data.py
  alpaca.py      Alpaca 1-minute + daily bars (raw minutes stored, adjusted per session from daily factors)
  coinbase.py    Coinbase 1-minute crypto candles (free, no keys)
  forex.py       currency pairs: ECB daily reference rates, FRED short rates -> rollover carry
  dukascopy.py   Dukascopy 1-minute forex candles (free, no keys)
  universe.py    index universes ("SP500"): point-in-time members + Alpaca adjusted daily closes
  futures.py     futures ("ES=F"): continuous contracts from the private vault's CME settlements, OI rolls, roll yield
  intraday.py    intraday strategies ("I"): minute grid, bars, timed decisions, 1-minute fill lag
  calendar.py    calendars: NYSE sessions, every UTC day (crypto), every weekday (forex); month/week-end flags
  backtest.py    simulation: 1-session lag, drifting holdings, costs; idle cash earns nothing
  metrics.py     stats: Sharpe, drawdown, deflated Sharpe, factor regression, decay
  validate.py    gate for (AI-written) strategy code: imports, schema, leverage, determinism (also a CLI)
  ledger.py      append-only live track record, simulated forward from the last recorded holdings
  loader.py      discovers strategies/<id>/ folders
  library.py     runs many strategies: reuses, extends or reruns each stored backtest (data/runs-cache/)
  report.py      writes results/*.json (format in docs/RESULTS_FORMAT.md)
  publish.py     is there anything new? and: site/ + results/ to the branch `live` (one commit, replaced)
strategies/<id>/ meta.json (schema: schemas/meta.schema.json) + strategy.py
results/       generated and read by the site. Published on the branch `live`, not part of main's history.
ledger/        live track record: registry.json + <id>.csv. Committed. NEVER edit rows by hand.
site/          Astro static website. Reads ../results at build time.
tests/         pytest
pipeline/      Milestone 2: AI paper ingestion (python -m pipeline)
  settings.py    pipeline settings: model, daily limit, repair rounds, sources, timeouts
  discover.py    arXiv + OpenAlex + SSRN (Crossref metadata) -> queue/candidates.jsonl (no AI)
  extract.py     paper -> meta.json draft (Claude, prompts/extract.md)
  coder.py       meta.json -> strategy.py, validated in a child process (Claude, prompts/code.md)
  process.py     batch: extract, code, gate (run.py --only + tests), publish, review notes
  cycle.py       the scheduled run (GitHub Actions, hourly): pull, discover, every new paper in batches, backlog, push. Only adds strategies
  host.py        where the scheduled work runs (host.txt: github or pc) and the switch between them; the PC's daily job
  local_setup.ps1  fallback: the same cycle from Windows Task Scheduler in a separate clone (task now disabled)
  server_setup.sh  fallback: the same on a Linux server (Oracle Cloud): deploy key, clone, uv venv, Claude Code, hourly cron
  queue/         seen / candidates / runs / human_reviews .jsonl, append-only. Committed.
  review/        <id>.md review notes; failed/<id>/ failed attempts (never in strategies/)
docs/          RESULTS_FORMAT.md (engine to site contract), ADDING_A_STRATEGY.md
archive/       shelved work, not used by anything: futures-collector/ (free Yahoo futures prices, on hold; Databento replaced it)
run.py         backtest every strategy and write results/
track.py       backtests + live ledger rows + results; --shard K/N and --merge split it over machines
```

## Commands (Windows PowerShell, from the repo root)
```
python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt   # first time only
.\.venv\Scripts\python -m pytest -q          # tests (offline, synthetic data)
.\.venv\Scripts\python -m engine.validate strategies/<id> [--json]   # validation checks only, PASS/FAIL, exit 0/1
.\.venv\Scripts\python run.py                # backtest everything and write results/
.\.venv\Scripts\python run.py --only <id>    # DRY RUN: validate + backtest one strategy, print checks, write nothing; exit 1 unless validation passed
.\.venv\Scripts\python track.py              # daily: append ledger rows, then rebuild results
.\.venv\Scripts\python -m engine.publish fetch    # copy the published results/ into this folder
.\.venv\Scripts\python -m engine.collect --vault ..\backpapers-data   # update the vault's prices by hand
cd site; npm install; npm run dev            # site at http://localhost:4321
cd site; npm run build                       # static site in site/dist (npm run build:fixtures: synthetic data)
cd site; npm run fixtures                    # regenerate site/fixtures (synthetic data; not committed)
.\.venv\Scripts\python -m pipeline doctor [--live]    # check the AI pipeline setup (--live: one tiny Claude call)
.\.venv\Scripts\python -m pipeline discover [--backfill]   # find papers (no AI)
.\.venv\Scripts\python -m pipeline process --limit 1  # Claude: extract + code + validate + publish the best queued paper
.\.venv\Scripts\python -m pipeline cycle [--backlog N] [--max-minutes M]   # the scheduled run (pull, discover, all new papers, backlog, push); GitHub Actions runs it hourly
.\.venv\Scripts\python -m pipeline status             # funnel metrics
.\.venv\Scripts\python -m pipeline host [github|pc]   # show / switch where the scheduled work runs (see "Hosting switch")
```
On Linux and in CI, use `python` and `pip` instead of the `.venv\Scripts\` paths.

## Rules that must not be broken
1. **No returns before 2018-01-01 are ever reported.** Warm-up data before then is only for signals.
2. **No look-ahead.** Strategies receive prices up to and including the decision date. Trades execute one session later (`EXEC_LAG`). Intraday strategies see only bars completed by the decision time and fill one minute later (`INTRADAY_EXEC_LAG_MIN`); a "close" decision fills at the next open (crypto and forex never close overnight, so there it fills one minute into the next session). Interest rates (forex carry) and index membership are used only from when they were known.
3. **Ledger rows are append-only.** Never recompute, edit or delete rows in `ledger/*.csv`. A change to a live strategy's code hash or settings (cost, exec lag, borrow spread, cash rate `RISK_FREE_TICKER`) starts a new `version` in `ledger/registry.json` from the session after the run that sees it; a new version is never credited with an already-closed session. Details: docs/RESULTS_FORMAT.md, `ledger/` section.
4. **Never present AI-generated code as a verified replication.** `meta.verified` is true only after a human checks the code against the paper.
5. **Copyright:** summaries and rationale are written in our own words. Link to papers and never host PDFs. Don't scrape SSRN.
6. Reported paper statistics (`meta.paper.reported`) stay `null` unless checked against the paper, with `source_note` saying where they came from. What the AI found goes in `meta.paper.noted`, which the site always marks as not checked (owner cares most about the paper Sharpe, 2026-12-24).

## Owner's decisions (keep unless the owner changes them)
- **In sample / out of sample** is split at the paper's publication (see the top of this file).
- **Idle cash earns nothing** (`config.RISK_FREE_TICKER = None`). Interest on cash is the owner's own overlay, not part of a strategy. Returns come from positions only; Sharpe is mean ÷ volatility with no risk-free rate subtracted; borrowing costs `BORROW_SPREAD_BPS`. Strategy texts must never say cash earns the T-bill rate.
- **Volume over caution:** derive a testable strategy from every paper that allows one, including abstract-only papers (documented assumptions, `confidence: low`) and ETF proxies. Multi-strategy papers yield up to `MAX_VARIANTS_PER_PAPER` extra entries, and the **goal of extra entries is uncorrelated returns**: a different signal family, asset class or horizon from the main entry, never near-copies of one idea on one asset (owner's decision, 2026-12-04; told to Claude in `prompts/extract.md` and `extract.py`).
- **Active over passive:** the owner wants strategies that trade on a signal (reversal, momentum, trend, carry, calendar effects, long-short spreads), not allocation or rotation schemes ("investing with extra steps"). `discover.style_score` ranks the queue this way and the extract prompt prefers the active rule.
- **Not the benchmark again** (owner, 2026-12-16: too many strategies were "simply the S&P with different volatility"): the extract prompt ("Strategies that mostly repeat their benchmark") prefers the long-short, hedged or other-market version of a rule and keeps long-only timing only if it is out of the market a good part of the time; `discover.PASSIVE_TERMS` ranks allocation and rotation papers down. **Volatility-dial papers go last** (owner, 2026-12-17: "always moved to the end of the queue ... only done if they're still there after EVERYTHING is processed"; not excluded, the correlation filter is enough): `discover.is_vol_dial` (volatility targeting, risk parity, risk budget, Kelly, Black-Litterman and similar, with no trading signal of their own) puts them after every other paper, classics and new papers included (`process.pending`), and they never count as new; when one is reached it is built, not rejected. **Allocation, portfolio and rotation papers go back too** (owner, 2026-12-21: "allocation, portfolio, or sector etf rotation stuff should get shoved to the back of the queue so creative strategies centered around phenomena are pushed"): `discover.is_allocation` (asset allocation, portfolio optimisation or choice, sector / ETF / style rotation, dual momentum and similar, unless the paper trades a phenomenon such as a reversal, calendar effect, event, carry or a long-short anomaly) puts them after every other paper and the classics, just before the volatility dials (`process._last`); they never count as new either. The library shows each strategy's correlation with its benchmark (Corr. column and filter, `site/src/lib/data.ts: benchmarkCorrelation`) and what it trades ("Traded with": stocks & ETFs, futures, crypto, forex); its filters are checkbox lists (several values at once).
- **Many real trading strategies, many markets** (owner, 2026-12-16: "Variety in bulk is the key to uncorrelation... I want real strategies. And lots of them."): the extract prompt ("Real trading strategies, on many markets") prefers rules with entries and exits, long-short, events and calendar triggers over rebalanced portfolios, adds a variant on another asset class (futures across asset classes, G10 pairs or crypto; `extract.other_markets`) when a paper tests one market only, and trades individual stocks for stock-level signals. On 2026-12-16 the library was 90% US stocks and ETFs (SPY in 84 strategies), 4 futures, 5 forex.
- **Data:** Yahoo daily closes for daily strategies (crypto pairs included); ECB reference rates + FRED short rates for daily forex; Alpaca free daily closes for the S&P 500 universe (delisted stocks included); Alpaca free 1-minute bars (US stocks/ETFs, from 2016), Coinbase free 1-minute candles (BTC/ETH/LTC, from 2017-12) and Dukascopy free 1-minute candles (G10 pairs, from 2017-12) for intraday strategies. All of it is free and collected every night into the owner's private data vault (`backpapers-data`), which backtests only read; `data/cache/` (gitignored) holds only what the vault does not have yet. Futures are the exception (2026-12-07): CME data bought from Databento, kept in the owner's private data vault (`backpapers-data`, folder next to this one) and read from there by `engine/futures.py`; licensed data, so never copied into this repo, `data/cache/`, logs or the site (strategy results only). The vault also collects Coinbase candles as a personal archive. **Never buy data (Databento or other) without the owner's explicit go**; the daily futures top-up has it (2026-12-16) and checks every quote (`vault/settings.py` limits since 2026-12-17: $0.02 a request, $0.50 a run and a UTC day, $2 a month, one request per UTC day, the day's spend re-checked before every purchase; normal run about $0.03, 45-day catch-up about $0.30); any other purchase needs a new go.
- **Futures settings** (`config.py`, built 2026-12-07 at the owner's request): NYSE sessions (252 a year), 3 bps per unit traded, each roll pays it twice on the position, no borrow rate on leverage or shorts (futures returns are excess returns; margin is idle cash and earns nothing), benchmark `spy-buy-hold`. Prices: CME settlement, else the daily bar's close only where the statistics don't reach yet. Contract 1 = most open interest (previous session's, as published) among the nearest `FUTURES_ROLL_CANDIDATES` (4) months with real open interest (at least 5% of the largest), never rolling back while it trades; this gives each market's active cycle (ES 4 rolls a year, GC 5, CL ~11). A settlement of exactly 0 means none. A universe is all futures or none; daily only.
- **Forex settings** (`config.py`, built 2026-12-04 at the owner's request): G10 currencies only, 2 bps per unit traded, the rollover credited daily with a 1% a year broker markup on gross exposure, positions need no cash (gross exposure = leverage), benchmark `fx-dollar-basket`. A universe is all currency pairs or none. Yahoo `EURUSD=X` rates stay NYSE signals.
- **S&P 500 universe** (built 2026-12-04 at the owner's request): point-in-time membership, stocks that leave the index are sold at the next decision, a delisted holding is closed at its last price. Never use a hand-picked list of today's stocks for a cross-sectional stock strategy.
- **Crypto settings** (`config.py`, decided 2026-12-04 when crypto was built): 365 days a year, 25 bps per unit traded, 10% a year borrow on leverage and on shorts, benchmark `btc-buy-hold`. A universe is all crypto pairs or none.
- **Late start** (owner's request, 2026-12-04): a daily strategy with an instrument that started trading after 2018 (a coin listed in 2020, a young ETF) starts its backtest once every instrument has a full warm-up window, instead of failing (`engine/backtest.py: report_start`). It needs at least `config.MIN_BACKTEST_YEARS` (3) years of backtest, and its benchmark is compared over the same dates. It never reports anything before 2018 (rule 1).
- **Every new paper first, then the backlog** (owner's decisions, 2026-12-06): the scheduled runs process every new paper before any old one. The owner cares about the end result: no new paper with a testable strategy may slip through (2026-12-06). A Claude error that is not the paper's fault (usage limit, login) never counts toward `MAX_ERRORS_PER_CANDIDATE` (`process.counts_as_error`). So "new" means published at most 30 days before discovery found it (`pipeline/settings.py NEW_PAPERS_DAYS`; OpenAlex lists journal papers weeks late), fixed at discovery, so a paper stays new until processed even if the computer was off or the usage limit hit; discovery looks back 35 days (`DISCOVER_DAYS`); a failed paper is retried once a week later (`FAILED_RETRY_DAYS`). The backlog (about 2,300 papers, mostly from the one-off backfill) is processed after the new papers, as the owner asked on 2026-12-06: each scheduled run takes up to the repository variable `BACKLOG_PER_RUN` (default 100, i.e. as many as fit) backlog papers once no new paper is waiting. Setting it to 0 means new papers only. **Pre-2010 classics** (owner's decision, 2026-12-13): `pipeline/classics.csv` (the older papers behind Open Source Asset Pricing's stock signals, plus hand-picked classics such as calendar effects, technical rules, carry and pairs) were queued once with `python -m pipeline classics`; they are processed LAST, after every new paper and the whole 2010-2025 backlog (`process.pending`); only volatility-dial papers come after them (see "Not the benchmark again"). **Models per step** (owner's decision, 2026-12-13, "Sonnet or Opus"): extract with Sonnet (`settings.EXTRACT_MODEL`), code with Opus (`settings.MODEL`).
- **Pipeline runs on GitHub Actions** (owner's decision, 2026-12-06): the owner made the repo public, so Actions minutes are unlimited and no computer has to stay on. `pipeline.yml` runs `cycle` every hour, starting no paper after 270 minutes (batches of 10 are pushed as they finish; concurrency allows one run at a time). It stops cleanly at the Claude usage limit, and the next hourly run carries on. GitHub starts scheduled runs late or skips some (in practice once or twice a day); the owner does NOT want the runs made continuous or more frequent (2026-12-08). A run can also be started by hand (Actions -> pipeline -> Run workflow). `cycle.start_next_run` (self-chaining: a run that used its whole time budget, or did its whole backlog quota, with papers still waiting starts the next one) is ON until 8pm Pacific on Wednesday 2026-12-30 (owner, 2026-12-23: "Turn on chaining again, do it for 1 week. Only turn off prematurely if I ask", because the owner has spare Claude usage), and then OFF by itself: the Cycle step passes `CHAIN_RUNS: ${{ vars.CHAIN_RUNS || '2026-12-30T20:00-08:00' }}`, and `cycle.chaining_on` takes `yes`, an end date (on through that UTC day) or an end date and time with offset (on until then). Switching it on again is the owner's call because it makes the runs continuous. The Windows task ("Backpapers pipeline") was removed on 2026-12-08. `local_setup.ps1` and `server_setup.sh` (Oracle Cloud) stay as fallbacks. Never run the pipeline in two places at once.
- **Hosting switch** (owner's request, 2026-12-16, for if the owner ever makes the code private): when the owner says "switch to my PC" or "switch to GitHub", run `python -m pipeline host pc` or `python -m pipeline host github` from this folder (`pipeline/host.py`). It writes `pipeline/host.txt`, comments out or restores the automatic triggers of `pipeline.yml`, `daily.yml` and `ci.yml` (between `# host:github-only` and `# host:end`), commits and pushes, and registers or removes the Windows tasks "Backpapers pipeline" (cycle every hour, `--max-minutes 50`, backlog 100) and "Backpapers daily" (`python -m pipeline daily`: track.py, commit the ledger, publish, weekdays 22:30 UTC) in a clone at %USERPROFILE%\backpapers-pipeline (the vault cloned next to it). `cycle` and `track.py` on GitHub, and `cycle` / `daily` on the PC, do nothing while the host is elsewhere (`cycle --anywhere` overrides). On the PC, work happens only while the computer is on and logged in, with the owner's own Claude login. A private repo gets 2,000 Actions minutes a month; a pipeline run takes about 4 hours and a daily run uses ten machines, so in PC mode nothing heavy may run on GitHub. Cloudflare builds the site from a private repo too, but the site shows every strategy's code.
- **Unattended** (owner's decision, 2026-12-08): nothing runs on the owner's computer; everything runs on GitHub Actions (this repo, and the private vault's `collect` workflow) and Cloudflare, and the site must keep working without maintenance. A run fails (GitHub then emails the owner) only when a person is needed. Known person-only items: the `CLAUDE_CODE_OAUTH_TOKEN` secret lasts one year (made about 2026-12-06; renew with `python -m pipeline setup-token`; the pipeline fails loudly when Claude refuses every call for a reason other than the usage limit), and the vault's `DATABENTO_API_KEY` secret (the futures top-up fails loudly without it). Keep it scaling, by these rules (rebuilt 2026-12-24 after runs of 4-5 hours, lost batches and frozen results):
  - **Backtests never wait for a download of what the vault has.** Daily prices are stored as the traded close plus a total-return index chained forward, so a dividend adds a row and rewrites nothing (`engine/store.py`). A market whose data lags makes only its own strategies wait at the last complete day (`status.json`), never record a wrong one.
  - **A new day costs a new day's work.** A stored backtest is reused when nothing it depends on changed, carried on over the new sessions when only new ones arrived (`bt.extend_backtest`; the older daily returns are compared first), and rerun in full otherwise and every `config.EXTEND_FULL_DAYS` to twice that. The key is per strategy: its code, meta, engine and the data it can read.
  - **The library is split over ten machines** (`track.py --shard K/10`, always the same strategies on the same machine, `library.shard_of`); free because the repo is public. When runs get long, raise the number in `daily.yml` and nowhere else. A machine that fails or runs out of time keeps what it finished; `--merge` publishes if only a few strategies are missing.
  - **The pipeline writes only strategies and its queue**, never `results/` or `ledger/`. The gate tests only the new strategy (`BACKPAPERS_TEST_ONLY`); CI tests the whole library in 8 parallel shards.
  - **Results are not kept in history:** the branch `live` is one commit, replaced each time.
  - A failed minute-data download is not the paper's fault: retried after `DATA_RETRY_DAYS`, at most `MAX_DATA_ERRORS` times.
- **Sanity checks on strategies** (2026-12-24, the owner asked whether extreme ones were bugged): all tested strategies stay listed, however bad, but one that never takes a position is `failed` (`bt.check_traded`), and an account that loses everything stops at -100%. The very negative Sharpes (-58, -28, ...) are real: thousands of trades a year times the trading cost.
- **Deflated Sharpe** (2026-12-24): the spread of the trials comes from their middle half (`metrics.dsr_threshold`), because a few strategies ruined by costs had set the bar at Sharpe 7.9, so everything showed 0.00.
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
`.github/workflows/daily.yml`, every two hours and after a push or a pipeline run that brought strategies: *plan* (`engine/publish.py plan`: new prices, strategies or code? else stop) -> ten *shards* (backtests and proposed ledger rows) -> *merge* (appends the ledger rows, commits `ledger/` to main, publishes `site/` + `results/` on the branch `live`). By hand with `dry_run` it commits and publishes nothing. Extra runs are harmless (idempotent). The vault is licensed data: never put it in a cache or an artifact, both are public here.

The prices come from the vault's own `collect` workflow (00:37 and 05:37 UTC, futures at 14:17), which runs `engine.collect` from this repo's main and needs the secrets `APCA_API_KEY_ID` / `APCA_API_SECRET_KEY` there.

`.github/workflows/pipeline.yml` runs the AI pipeline (`python -m pipeline cycle`) every hour with the `CLAUDE_CODE_OAUTH_TOKEN` secret (logs in the Actions run). Each batch commits `strategies/` and `pipeline/queue|review/` only. A strategy's live record starts when a daily run registers it, so the pipeline starts `daily.yml` after a push that brought new strategies, at most every 90 minutes (`cycle.start_tracking`).

Cloudflare rebuilds `site/` on every push to its production branch, which should be `live` (build `npm run build`, path `site`, deploy `npx wrangler deploy` with `site/wrangler.jsonc`). Until the owner has switched it from `main` to `live`, the daily run also commits `results/` to main. See the README for deployment steps.

## Pipeline rules
- AI output never lands in `strategies/` unless it passed `engine.validate` and the publish gate. Failed attempts go to `pipeline/review/failed/<id>/`, because the test suite imports every `strategies/*/strategy.py`.
- The pipeline forces `origin: "ai-generated"`, `verified: false`, `citation_verified: false`, and keeps `paper.reported` null (the AI's figures go to `pipeline/review/<id>.md`) unless `settings.ALLOW_AI_REPORTED_STATS` is on.
- Generated code runs only in child processes without secrets (`pipeline/settings.py` `SECRET_ENV_VARS`). Claude runs with all tools disabled.
- Never send personal details (name, email) to arXiv, OpenAlex or any other API.
