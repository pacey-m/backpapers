# Results format (engine → site contract)

The engine (`run.py`, and `track.py --merge` in the daily run) writes these files. The site (`site/`) only reads them, on the branch `live`, which every daily run replaces (`engine/publish.py`); `state.json` there remembers what they were made from. **If you change a field, update this file, the writer in `engine/report.py`, and the reader in `site/src/lib/data.ts` together.**

General rules
- Dates are strings `"YYYY-MM-DD"` (months are `"YYYY-MM"`).
- Returns, volatility, drawdowns and weights are **fractions**: `0.12` means 12%. Sharpe ratios and t-stats are plain numbers.
- Anything unknown or not computable is `null`, never `NaN`. Every file is valid strict JSON.
- All performance figures are net of trading costs and start on the first NYSE session on or after `OOS_START` (2018-01-01), unless a field says otherwise.
- Sharpe and Sortino are annualised (×√252), computed on the net daily returns themselves: idle cash earns nothing and no cash rate is subtracted. `sharpe_above_cash` is the version papers report.
- **Crypto strategies** (every instrument a crypto pair such as `BTC-USD`) run on the 24/7 calendar: their series have one row per UTC day (weekends included, first day 2018-01-01), they are annualised with √365 and compared with bitcoin buy and hold (`config.crypto.benchmark_id`). `backtest.calendar` / `backtest.periods_per_year` say which applies. Where all strategies share one date axis (`returns.json`, `correlation.json`, `factors`), crypto returns are compounded into NYSE sessions first (Saturday and Sunday count toward Monday).
- **Forex strategies** (every instrument a currency pair such as `EUR_USD`) run on the 24/5 calendar: one row per weekday (holidays included, first day 2018-01-01), annualised with √260 and compared with the dollar basket (`config.forex.benchmark_id`). Their returns include the daily rollover (interest-rate difference) minus the broker markup. They are put on NYSE sessions the same way as crypto (an NYSE holiday counts toward the next session).
- **Futures strategies** (every instrument a futures ticker such as `ES=F`) run on the futures calendar: NYSE sessions, annualised with √252 and compared with `spy-buy-hold`. Prices are CME settlements of the contract held (rolled on open interest, back-adjusted); each roll costs twice the trading cost on the position. Their series sit on NYSE sessions directly. The data comes from the owner's private vault and is never written to this repo; only strategy results are.
- **Index universes**: a strategy whose `instruments` contain `"SP500"` trades that index's point-in-time members. Its `current_weights` and ledger `weights` name individual stocks (Alpaca tickers such as `BRK.B`).
- **In sample / out of sample** is split at the paper's publication: out of sample starts on 1 January of the year after `meta.paper.year` (`engine/metrics.py: publication_cutoff`). Benchmarks have no paper, so all of their data counts as out of sample. `OOS_START` is only the start of the reported backtest.

## `results/index.json`: library table (one row per strategy)

```jsonc
{
  "generated_at": "2026-11-20T22:15:00Z",
  "oos_start": "2018-01-01",
  "data_start": "2018-01-02",       // first session with reported returns
  "data_end": "2026-11-20",         // last session with data
  "n_trials": 8,                    // strategies counted for the deflated Sharpe ratio
  "benchmark_id": "spy-buy-hold",
  "backtests": {"reused": 380, "rerun": 4, "extended": 600,
                "why": {"new": 4, "new sessions (extended)": 600}},   // run.py / track.py: backtests reused
                                   // from data/runs-cache, run again, or extended (only new sessions since and
                                   // the older daily returns unchanged: the stored run is carried on over them,
                                   // engine/backtest.py: extend_backtest; a full rerun every
                                   // config.EXTEND_FULL_DAYS to twice that), and why (first changed
                                   // part of the key: new, engine, data, code, meta); null when nothing was cached
  "config": {                       // copied from engine/config.py so the Methodology page never drifts
    "oos_start": "2018-01-01", "exec_lag": 1, "max_gross_leverage": 2.0,
    "cost_bps": 1.0, "half_spread_bps": 5.0,         // stocks and ETFs: a trade costs cost_bps + half the ticker's measured spread (half_spread_bps where unmeasured)
    "short_borrow_bps": 50.0, "hard_to_borrow_bps": 500.0,   // yearly fee on shorts; the second for config.HARD_TO_BORROW
    "borrow_spread_bps": 150.0,      // yearly, on borrowed cash, on top of the federal funds rate. Idle cash earns nothing
    "factor_model": "FF5+MOM", "factor_se": "Newey-West HAC, 5 lags", "cluster_threshold": 0.5,
    "oos_min_days": 63,              // sessions a period needs before its Sharpe / CAGR / vol are reported
    "min_backtest_years": 3,         // a late-starting strategy needs at least this many years of backtest
    "crypto": {"cost_bps": 25.0, "borrow_spread_bps": 1000.0,   // crypto: cost per unit traded; borrow rate paid on leverage AND shorts
               "days_per_year": 365, "benchmark_id": "btc-buy-hold",
               "intraday_tickers": ["BTC-USD", "ETH-USD", "LTC-USD"]},   // pairs with Coinbase 1-minute data
    "forex": {"cost_bps": 1.0, "financing_spread_bps": 100.0,   // forex: cost per unit traded on top of half the pair's spread; rollover markup on gross exposure
              "days_per_year": 260, "benchmark_id": "fx-dollar-basket",
              "currencies": ["USD", "EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD", "NOK", "SEK"],
              "rate_series": {"USD": "DFF", "EUR": "ECBDFR", "...": "..."}},   // FRED series of each currency's short rate
    "futures": {"cost_bps": 1.0,   // futures: cost per unit traded on top of half the market's spread; each roll pays both twice
                "days_per_year": 252, "benchmark_id": "spy-buy-hold", "max_rank": 3,
                "roll": "most open interest (previous session's) among the nearest 4 months with real open interest, never back",
                "markets": {"ES=F": "E-mini S&P 500", "...": "..."}},   // the 41 futures markets (ROOT=F; ROOT2=F = 2nd contract)
    // "SP500_ACCOUNTS" is the same index, for strategies that also read the companies' accounts (engine/accounts.py)
    "universes": {"SP500": {"name": "S&P 500", "data_start": "2016-01-04",   // index universes; prices start data_start
                            "members_today": 503, "stocks": 771}}            // null counts: not loaded this run
  },
  "strategies": [
    {
      "id": "tsmom-moskowitz-2012",
      "name": "Time-Series Momentum",
      "status": "active",                       // active | not_replicable | failed | retired
      "status_reason": null,                    // engine error text (first 500 chars) if the run failed, else meta.status_reason
      "origin": "hand-coded",                   // hand-coded | ai-generated
      "verified": false,
      "is_benchmark": false,
      "category": "trend",
      "asset_class": ["multi-asset"],
      "instruments": ["SPY", "EFA"],
      "rebalance": "M",                   // D, W, M, or I (intraday: decides at times of day on minute data)
      "calendar": "nyse",                 // "nyse" (exchange-listed), "crypto" (24/7, every UTC day), "forex" (24/5, every weekday) or "futures" (NYSE sessions); from meta.instruments
      "summary": "One sentence.",
      "paper": {"title": "...", "authors": ["..."], "year": 2012, "journal": "...", "url": "..."},  // null for benchmarks
      "backtest": {"cagr": 0.05, "vol": 0.10, "sharpe": 0.4, "max_drawdown": -0.2, "total_return": 0.6,
                   "start": "2018-01-02", "start_note": null},  // null if not run; start_note as in the detail file
      "live": {"start": "2026-11-20", "end": "2026-11-20", "days": 0, "total_return": null, "sharpe": null},  // null if not tracked
      "decay": {"paper_sharpe": null, "paper_sharpe_checked": false, "oos_start": "2018-01-02", "oos_sharpe": 0.4, "delta": null},  // oos = after publication; delta = oos_sharpe - paper_sharpe
      "deflated_sharpe": 0.31,                  // probability in [0,1], or null
      "turnover": 3.2,                          // annual, two-sided, as a fraction of NAV
      "breakeven_bps": 40.0,                    // cost per unit traded that would erase the return = gross (pre-cost) return / turnover; null if that return <= 0 or turnover is 0
      "cluster": 1                              // see correlation.json; null if not active
    }
  ]
}
```

## `results/strategies/<id>.json`: one per strategy (detail page)

```jsonc
{
  "id": "tsmom-moskowitz-2012",
  "meta": { /* full copy of strategies/<id>/meta.json */ },
  "code": "full source of strategy.py, or null",
  "code_hash": "sha256 hex, first 12 chars, or null",
  "status": "active",
  "error": null,                         // error text if the backtest or validation failed
  "validation": {                        // null if meta.json is unreadable or validation itself crashed (see "error")
    "passed": true,
    "checks": [{"name": "imports", "passed": true, "detail": "only allowed modules (__future__, dataclasses, engine.interface, math, numpy, pandas, typing)"}]
  },
  "backtest": {                          // null if not run
    "start": "2018-01-02",               // later for a late start (see start_note)
    "end": "2026-11-20",
    "start_note": null,                  // late start only: why, e.g. "SOL-USD is priced only from 2020-04-10 and the
                                         // strategy needs 30 sessions of its prices before the first trade"
                                         // (engine/backtest.py report_start); every series below starts at "start",
                                         // the benchmark included; returns.json has nulls before it
    "cost_bps": 2.7,                     // average cost of its trades (engine/costs.py); null if it never traded after the start
    "calendar": "nyse",                  // "crypto": one row per UTC day; "forex": one per weekday (both start 2018-01-01)
    "periods_per_year": 252,             // annualisation: 252 (nyse), 365 (crypto) or 260 (forex)
    "benchmark_id": "spy-buy-hold",      // what "benchmark" means below: spy-buy-hold, btc-buy-hold for crypto, fx-dollar-basket for forex
    "stats": {
      "total_return": 0.6, "cagr": 0.05, "vol": 0.10, "sharpe": 0.4, "sortino": 0.6,   // sharpe: mean / volatility, nothing subtracted
      "sharpe_above_cash": 0.3,           // after subtracting what the invested cash could have earned (costs.funding), as papers do
      "max_drawdown": -0.2, "max_drawdown_start": "2020-02-19", "max_drawdown_end": "2020-03-23",
      "calmar": 0.25, "skew": -0.5, "kurtosis": 4.0,           // kurtosis = excess kurtosis
      "best_month": 0.08, "worst_month": -0.12, "pct_positive_months": 0.6,
      "avg_gross_exposure": 0.95, "turnover": 3.2, "breakeven_bps": 40.0,
      "psr": 0.9,                         // probabilistic Sharpe ratio vs SR*=0
      "deflated_sharpe": 0.31,            // Bailey & Lopez de Prado (2014), n_trials = library size; the spread of the
                                          // trials is taken from their middle half (IQR / 1.349), so that a few
                                          // strategies ruined by trading costs do not set the bar for all
      "beta_to_benchmark": 0.4, "correlation_to_benchmark": 0.5
    },
    "benchmark_stats": { /* same keys as stats, for the benchmark over the same dates; null for the benchmark itself */ },
    "equity":    {"dates": ["2018-01-02"], "values": [1.0072], "benchmark": [1.0072]}, // growth of $1: NAV after each day's return
    "drawdown":  {"dates": ["2018-01-02"], "values": [0.0],    "benchmark": [0.0]},    // NAV / running peak - 1 (the start of 1.0 counts as a peak)
    "annual_returns":  [{"year": 2018, "return": -0.02, "benchmark": -0.05}],      // last year is year-to-date
    "monthly_returns": [{"month": "2018-01", "return": 0.01}]
  },
  "live": {                               // null if never registered
    "start": "2026-11-20",                // live_start from ledger/registry.json
    "end": "2026-11-20",                  // last ledger row date (== start if no rows yet)
    "version": 1,                         // current (latest) version
    "versions": [                         // every version in ledger/registry.json, oldest first
      {"version": 1, "code_hash": "abc123def456", "from": "2026-11-20",
       "settings": {"calendar": "nyse", "exec_lag": 1, "cost_bps": 1.0, "borrow_spread_bps": 150.0, "short_borrow_bps": 50.0, "financing_spread_bps": 0.0}}
    ],                                    // settings is null for entries registered before settings were recorded
    "days": 0,                            // number of ledger rows
    "stats": null,                        // same keys as backtest.stats once days >= 20, else null
    "total_return": null,
    "equity": {"dates": [], "values": []},
    "recent": [{"date": "2026-11-23", "version": 1, "return": 0.001, "nav": 1.001}]  // last 30 rows, newest last
  },
  "decay": {
    "paper_sharpe": null,                 // meta.paper.reported.sharpe (checked by a person), else meta.paper.noted.sharpe (noted by the AI)
    "paper_sharpe_checked": false,        // true only for meta.paper.reported; the site marks the others "not checked"
    "paper_sample_end": 2009,
    "publication_year": 2012,             // meta.paper.year: defines the in-sample / out-of-sample split
    "oos_start": "2018-01-02",            // first out-of-sample session: on/after 1 Jan of publication_year + 1
                                          // (and on/after OOS_START); null if there is none yet
    "oos_sharpe": 0.4,                    // = out_of_sample.sharpe (null if none, or < oos_min_days sessions)
    "in_sample": null,                    // period before publication; null if published before the backtest starts
    "out_of_sample": {                    // period after publication; null if there is none yet
      "start": "2018-01-02", "end": "2026-11-20", "days": 2240,
      "total_return": 0.6, "max_drawdown": -0.2,
      "cagr": 0.05, "vol": 0.10, "sharpe": 0.4,      // null below oos_min_days sessions
      "benchmark_total_return": 1.1,                  // benchmark over the same dates; null on the benchmark itself
      "benchmark_sharpe": 0.6                         // null below oos_min_days sessions or on the benchmark itself
    },
    "post_sample_start": "2018-01-02",    // secondary: first date after BOTH the paper's data sample end and OOS_START
    "post_sample_sharpe": 0.4,
    "delta": null,                        // oos_sharpe - paper_sharpe
    "ratio": null                         // oos_sharpe / paper_sharpe
  },
  "factors": {                            // null if not enough overlap with the factor data
    "model": "FF5+MOM",
    "start": "2018-01-02", "end": "2026-09-30", "n_obs": 2200,
    "alpha_annual": 0.01, "alpha_t": 0.5, "r2": 0.6,
    "betas": {"Mkt-RF": {"beta": 0.4, "t": 20.0}, "SMB": {"beta": 0.0, "t": 0.1}, "HML": {}, "RMW": {}, "CMA": {}, "MOM": {}}
  },
  "current_weights": {"date": "2026-11-20", "weights": {"SPY": 0.5, "EFA": 0.5}, "cash": 0.0,
                      "last_rebalance": "2026-10-30"}
                                          // end-of-day HOLDINGS of the backtest on the last session (drifted
                                          // since the last rebalance, so gross can exceed the target cap
                                          // slightly), not targets. last_rebalance = date of the most recent
                                          // rebalance, or null; older files may lack the key
}
```

`status` is `failed` (with `error` set) when validation fails, the backtest raises, the strategy never takes a position, or, for a `not_replicable` strategy, when its meta.json does not match the schema (`error` starts with `meta.json invalid: `).

Notes on the backtest series
- An account that loses everything stops there: that day's return is -1, `equity` stays 0 and nothing is traded afterwards (`max_drawdown` -1).
- `equity.values[0]` is `1 + r` of the first reported day; the implicit starting value of 1.0 is not included. So `drawdown.values[0]` is negative if the first day lost money.
- `equity.benchmark`, `drawdown.benchmark` and `annual_returns[].benchmark` are `null` only when the benchmark has no result. On the benchmark's own file they repeat its own series, `benchmark_stats` is `null`, and `beta_to_benchmark` / `correlation_to_benchmark` are 1.

`not_replicable` strategies still get a file, with `code`, `backtest`, `live`, `factors` and `current_weights` set to `null` and `decay` holding only paper fields.

## `results/returns.json`: daily net returns of every active strategy (portfolio builder)

```jsonc
{
  "dates": ["2018-01-02", "..."],
  "series": {"tsmom-moskowitz-2012": [0.001, null, "..."]}   // aligned to dates; null = no data
}                                         // dates are NYSE sessions; crypto and forex series are compounded into them
```

## `results/correlation.json`: return correlations and clusters

```jsonc
{
  "method": "Pearson correlation of daily net returns since OOS start, on NYSE sessions (crypto returns compounded into them); average-linkage clustering on 1 - correlation, cut at 1 - threshold",
  "threshold": 0.5,
  "ids": ["..."],
  "names": ["..."],
  "matrix": [[1.0, 0.3], [0.3, 1.0]],
  "clusters": [{"cluster": 1, "members": ["id-a", "id-b"]}]
}
```

## `ledger/`: live track record (source of truth, append-only, committed to git)

- `ledger/registry.json`: `{"<id>": {"live_start": "YYYY-MM-DD", "versions": [{"version": 1, "code_hash": "abc123def456", "from": "YYYY-MM-DD", "settings": {"calendar": "nyse", "exec_lag": 1, "cost_bps": 1.0, "borrow_spread_bps": 150.0, "short_borrow_bps": 50.0, "financing_spread_bps": 0.0}}]}}`
  - `code_hash`: sha256 of `strategy.py` with LF line endings, first 12 hex characters.
  - `settings`: the engine settings besides the code that move live returns (`ledger.version_settings`: `calendar`, `exec_lag`, `cost_bps`, `borrow_spread_bps`, `short_borrow_bps`, `financing_spread_bps`; `cost_bps` is what a trade costs on top of half the spread. Before 2026-12-25 it was the whole cost). Entries written before `settings` existed lack it and are compared on `code_hash` only. Crypto strategies also record `"calendar": "crypto"` and `short_borrow_bps`, and their `borrow_spread_bps` is the crypto rate; their rows are UTC days, so a Monday run appends Saturday and Sunday too. Forex strategies record `"calendar": "forex"`, `short_borrow_bps` and `financing_spread_bps` (the rollover markup); their rows are weekdays, holidays included.
  - `from`: the first session the version is credited with. Version 1 has `from` = `live_start`.
- `ledger/<id>.csv`: columns `date,version,ret,cost,nav,weights`, where `weights` is a JSON object of the post-trade holdings at that day's close (10 significant digits). **Rows are never edited or deleted.** `track.py` only appends sessions after the last row.

How rows are produced (`engine/ledger.py`, run by `track.py` after the close)
- **Registration.** `live_start` is the last completed session. No row is written for it; NAV is 1.0 at its close, holding the backtest's portfolio at that close.
- **Forward simulation.** Each run simulates forward from the last recorded holdings and NAV, for every session after the last row. Rows are never re-derived from a fresh backtest. Sessions missed by an outage are filled by the same frozen code, which was fixed before those prices existed, so this is not a backfill. Position entry dates and prices (`ctx.entry_date` / `ctx.entry_price`, used by entry/exit strategies) are rebuilt each run from the recorded `weights` column, with the backtest's holdings covering the time before `live_start`; nothing extra is stored.
- **New version.** A change of `code_hash` or of any `settings` value starts a new version. A new version is never credited with a session that has already closed:
  1. The unrecorded sessions up to that run's last completed session are appended under the OLD version, holding the last recorded weights with no trades.
  2. The new version's `from` is the first session AFTER that run.
  3. The new code makes a forced initial decision at that run's close, executed at the close of `from`, and pays cost on |target - recorded holdings|.
