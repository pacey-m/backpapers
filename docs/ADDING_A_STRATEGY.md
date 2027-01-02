# Adding a strategy

This page is for adding one by hand. To have Claude do it from a paper, see [pipeline/README.md](../pipeline/README.md) (`python -m pipeline add <arXiv id or DOI>`, then `python -m pipeline process --key <key>`). The pipeline follows the same rules and runs the same checks.

A strategy is one folder, `strategies/<id>/`, holding two files. The engine finds it automatically.

| File | Purpose |
|---|---|
| `meta.json` | Everything the site shows that the engine does not compute: name, paper, rules, replication notes. Schema: `schemas/meta.schema.json`. |
| `strategy.py` | The code. It defines `class Strategy(BaseStrategy)` (see `engine/interface.py`). It is required when `status` is `"active"`. |

The id follows the pattern `<short-name>-<first-author>-<year>`, for example `tsmom-moskowitz-2012`. It is lowercase with hyphens and equals the folder name and `meta.id`.

## 1. Write `meta.json`

Copy an existing one, such as `strategies/gtaa-faber-2007/meta.json`, and edit it.
- `instruments` lists the exact Yahoo tickers the code trades. It must equal `Strategy.universe`.
- `rebalance` must equal `Strategy.rebalance`: `"D"` is daily, `"W"` is the last session of each week, `"M"` is the last session of each month, `"I"` is intraday (see below).
- `rules` describes in plain English exactly what `strategy.py` does, so a reviewer can audit one against the other.
- `paper.noted` (optional: `sharpe`, `annual_return`, `annual_vol`, `source_note`) holds figures nobody has checked yet; the site marks them. `paper.reported.*` stays `null` until someone has checked it against the paper, and `source_note` says where the number came from (CLAUDE.md rule 6).
- `verified` stays `false` until a human has checked the code against the paper (rule 4).
- `cost_bps` is always `null`: the engine knows what each instrument costs to trade (`engine/costs.py`).
- For a paper that can't be replicated with free data, set `"status": "not_replicable"`, give a `status_reason`, set `"instruments": []` and leave out `strategy.py`. The site still lists it. If its meta.json breaks the schema, it shows as `failed` (`meta.json invalid: ...`).
- The schema also enforces: every status other than `active` needs a `status_reason`; `not_replicable` needs empty `instruments`; `paper` is required unless `is_benchmark` is true.

## 2. Write `strategy.py`

```python
"""<Strategy name>.

Paper: <Authors> (<year>), "<Title>", <Journal> <vol>(<issue>), <pages>. doi:<doi>

Rules (meta.json "rules"):
1. ...
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context


class Strategy(BaseStrategy):
    universe = ["SPY", "AGG"]   # == meta.instruments
    rebalance = "M"             # == meta.rebalance
    lookback = 260              # sessions of history passed to weights()

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ret = prices.iloc[-1] / prices.iloc[-253] - 1.0
        return {"SPY": 1.0} if ret["SPY"] > 0 else {"AGG": 1.0}
```

What the engine guarantees:
- `prices` holds adjusted closes for `universe` only. Rows end at the decision date and include it, and there are at most `lookback` of them. The frame is a copy.
- `ctx` (`Context`) gives `date`, `session_of_month`, `sessions_left_in_month`, `is_month_end` and `is_week_end`. It also gives the positions held at that close: `ctx.holdings` (`{ticker: weight}`), `ctx.entry_date` and `ctx.entry_price` (the session that opened each position and its adjusted close), and `ctx.sessions_held(ticker, prices)`.
- The returned weights are fractions of NAV. Missing tickers get 0, and negative means short. Whatever is left over is cash, which earns nothing. Borrowed cash (weights above 100%) pays the federal funds rate plus `BORROW_SPREAD_BPS` a year, a short position `SHORT_BORROW_BPS` (`HARD_TO_BORROW_BPS` for the funds in `HARD_TO_BORROW`), and a trade half the ticker's bid-ask spread plus `COST_BPS`.
- Returning `None` means "no change": nothing is traded and positions keep drifting. A single ticker set to `None` keeps just that position (`{"SPY": None, "TLT": 0.0}`).
- The order executes at the close of the next session (`EXEC_LAG = 1`). Between rebalances, holdings drift with prices.
- The engine places one forced first decision two sessions before 2018-01-01, so the portfolio is already invested when reporting starts. That decision is usually not a month-end, so don't assume `ctx.is_month_end` is true.
- Make `lookback` large enough for your longest signal. A 252-session return needs 253 rows, so use something like 300. Warm-up data starts at `config.DATA_START` (2015-01-01).

### Entry/exit strategies

A strategy that trades on conditions rather than a calendar uses `rebalance = "D"`, so it is asked every session, and returns `None` on days when nothing fires. Example: buy SPY after a 3-day losing streak, sell after 5 sessions or on a 5% close-to-close loss from entry.

```python
class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        spy = prices["SPY"]
        if "SPY" in ctx.holdings:
            loss = spy.iloc[-1] / ctx.entry_price["SPY"] - 1.0
            if ctx.sessions_held("SPY", prices) >= 5 or loss <= -0.05:
                return {"SPY": 0.0}           # exit
            return None                       # hold, no trade
        if (spy.diff().iloc[-3:] < 0).all():
            return {"SPY": 1.0}               # enter
        return None                           # stay flat
```

Stops are checked on daily closes only (use an intraday strategy, below, to check them during the day). In live tracking, entry dates come from the recorded ledger rows, so they match what was actually held.

### Intraday strategies (`rebalance = "I"`)

For US stocks and ETFs, a strategy can decide at fixed times of day on 1-minute data from Alpaca (free; set the keys first, README "Intraday data"). Example: a 30-minute opening-range breakout on QQQ that is always flat overnight.

```python
class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    bar = "30Min"
    fields = ["high", "low", "close"]
    decision_times = ["10:00", "close-1"]   # after the first half hour; one minute before the close
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.time.hour == 10:              # the 09:30-10:00 bar is the opening range
            first = prices.iloc[-1]
            mid = (first[("high", "QQQ")] + first[("low", "QQQ")]) / 2
            return {"QQQ": 1.0 if first[("close", "QQQ")] > mid else -1.0}
        return {}                            # "close-1": flat at the close (fills at the close)
```

What the engine does:
- `decision_times`: `"HH:MM"` (US Eastern), `"close"` or `"close-N"` (N minutes before the close, which also works on early-close days).
- `prices`: the last `lookback` bars completed by the decision time (a bar still in progress is left out), indexed by bar end time. One column per ticker for `fields = ["close"]`, otherwise `(field, ticker)` columns. Bars never span two sessions, and adjust for splits and dividends.
- Orders fill at the price one minute after the decision (`config.INTRADAY_EXEC_LAG_MIN`). A `"close"` decision fills at the next session's open. Trades cost the same as for daily strategies.
- Positions held at the close stay open overnight. `ctx.time`, `ctx.is_close`, `ctx.entry_date` (the fill time) and `ctx.entry_price` (the fill price) are available.
- Results are still daily (close to close), so intraday and daily strategies are compared on the same footing.

### Crypto strategies

A strategy whose tickers are all crypto pairs (`BTC-USD`, `ETH-USD`, ...: names ending in `-USD`, the same on Yahoo and Coinbase) runs on the **24/7 crypto calendar**. Nothing else changes in the code you write:
- Every UTC calendar day is a session that closes at 24:00 UTC, weekends included. `prices` has a row per day, `lookback` counts days, `ctx.is_week_end` is Sunday and `ctx.is_month_end` the last day of the month. Annualise with 365, not 252.
- A universe is all crypto or no crypto (validation rejects a mix).
- Daily closes come from Yahoo: BTC-USD and LTC-USD from 2014, most other large coins from 2017-11-09 (so a lookback of at most ~50 days if the backtest is to start in 2018). A longer lookback, or a coin listed later (SOL, AVAX, ...), starts the backtest later; see "Late start" below.
- Intraday (`"I"`) works for BTC-USD, ETH-USD and LTC-USD on Coinbase's free 1-minute candles (no keys). `decision_times` are UTC (`"HH:MM"` 00:01-23:59, `"close"` = 24:00 UTC, `"close-N"`), and a `"close"` decision fills one minute into the next day. The first download of a coin takes about 35 minutes; later runs fetch only new days.
- Defaults: 25 bps per unit traded (`config.CRYPTO_COST_BPS`), and both leverage and short positions pay 10% a year (`config.CRYPTO_BORROW_SPREAD_BPS`). The benchmark is `btc-buy-hold`.

```python
class Strategy(BaseStrategy):              # weekly crypto momentum: hold the coin that rose most in 4 weeks
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "W"                        # every Sunday (24:00 UTC), filled at Monday's close
    lookback = 29

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        past = prices.iloc[-1] / prices.iloc[-29] - 1.0   # 28 days
        return {past.idxmax(): 1.0}
```

### Forex strategies

A strategy whose tickers are all currency pairs written `BASE_QUOTE` (`EUR_USD`, `USD_JPY`, `EUR_GBP`, ...) runs on the **24/5 forex calendar**. Pairs come from `config.FOREX_PAIRS`: any two of the G10 currencies (USD EUR JPY GBP CHF CAD AUD NZD NOK SEK) in market order. (Yahoo FX rates such as `EURUSD=X` are different: they stay NYSE-calendar signals, as in `fx-carry-mom-value-barroso-2015`.)
- Every weekday is a session, holidays included. `lookback` counts weekdays, `ctx.is_week_end` is Friday, annualise with 260.
- Prices are QUOTE per BASE from the ECB's daily reference rates (from 1999, free, one file). +0.5 on `EUR_USD` is long euros worth half of NAV against dollars; -0.5 on `USD_JPY` is long yen against dollars. Positions need no cash, so gross exposure is the leverage.
- Each session a position earns its base currency's short-term rate and pays its quote currency's (the rollover, `engine/forex.py`, rates from FRED used only once they were known), minus the broker markup `config.FOREX_FINANCING_SPREAD_BPS` (1% a year) on every open position. Strategies read the rate difference as `ctx.carry[pair]` (a yearly fraction) for carry signals.
- Trades cost half the pair's spread (`config.FOREX_HALF_SPREAD_BPS`) plus `config.FOREX_COST_BPS` (1 bp). The benchmark is `fx-dollar-basket`; `fx-carry-lustig-2011` is a worked example of a carry strategy.
- Daily, weekly or monthly only. Intraday (`"I"`) is not available for currency pairs, because no free source has complete 1-minute prices (Dukascopy refuses requests, FXCM's archive misses months).

```python
class Strategy(BaseStrategy):              # long the higher-rate currency of a pair, monthly
    universe = ["AUD_USD"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"AUD_USD": 1.0 if ctx.carry.get("AUD_USD", 0.0) > 0 else -1.0}
```

### Futures strategies

A strategy whose tickers are all futures, written like Yahoo's continuous tickers (`ES=F`, `CL=F`, `ZN=F`, ...), runs on the **futures calendar**: NYSE sessions with futures settings. The markets are the 41 in `config.FUTURES_ROOTS` (equity indices, Treasuries and SOFR, energy, metals, grains, livestock, the CME softs look-alikes and currencies). Prices come from the owner's **private data vault** (repo `backpapers-data`, folder `config.FUTURES_DATA_DIR`): CME's daily settlement prices from Databento, from 2012. Without that folder (`BACKPAPERS_FUTURES_DIR`), futures strategies fail `data_coverage`.
- `"ES=F"` holds the front contract, `"ES2=F"` the next one, `"ES3=F"` the one after (`engine/futures.py`). The front is the contract with the most open interest among the nearest four months that have real open interest (thin serial months don't count), using the open interest published for the previous session (no look-ahead), and it never rolls back while it trades.
- `prices` are back-adjusted: every daily return is the return of the contract actually held, and the last price is a real settlement price. Earlier levels are scaled, and a new roll rescales them, so use returns, ratios and moving averages, not fixed levels. Never compare `ES=F` with `ES2=F` price levels; use `ctx.carry`.
- `ctx.carry[ticker]` is the annualised roll yield of the contract held against the next listed month (+ = backwardation). It is a signal only: the prices already include it. Missing when unknown.
- Weights are notional exposure. Positions need no cash and pay no borrow rate (futures returns are excess returns), so gross exposure is the leverage.
- Trades cost half the market's spread (`config.FUTURES_HALF_SPREAD_BPS`) plus `config.FUTURES_COST_BPS` (1 bp), and every roll pays that twice on the position (sell the old contract, buy the new one). Daily only (`D`, `W`, `M`). The benchmark is `spy-buy-hold` (same sessions).
- Contracts are large: note the capital needed in the deviations.

```python
class Strategy(BaseStrategy):              # long gold when its 12-month return is positive, else short
    universe = ["GC=F"]
    rebalance = "M"
    lookback = 253

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        past = prices["GC=F"].iloc[-1] / prices["GC=F"].iloc[0] - 1.0
        return {"GC=F": 1.0 if past > 0 else -1.0}
```

### Stock strategies on the S&P 500 (no survivorship bias)

To pick stocks, put the index name in the universe instead of tickers: `universe = ["SP500"]` (and `"instruments": ["SP500"]`), optionally with tickers outside the index such as `["SP500", "SPY"]`.
- On each decision date `prices` has one column per stock that was in the S&P 500 that day and has a price, plus the extra tickers. Membership is point in time (`engine/universe.py`): stocks later removed, taken over or bankrupt are there while they were members.
- The columns change between decisions, so take tickers from `prices.columns`. A stock listed recently has NaN at the start of the window; skip stocks without the history a signal needs.
- Weights may only name today's columns. A held stock that left the index is sold at the next decision; a held stock whose prices stop (delisted) is closed at its last price.
- Prices are adjusted daily closes from 2016 (Yahoo for today's members, Alpaca for stocks that left; keys needed to download: `.env` or GitHub secrets), so a `lookback` over about 500 starts the backtest later (see "Late start"). Daily rebalancing only (D, W or M).
- `data_coverage` checks that at least `config.UNIVERSE_MIN_COVERAGE` (97%) of the members have a price on every session, and its detail says how the membership was assembled. `momentum-jegadeesh-1993` is a worked example.
- Never hard-code a list of today's large stocks: that is the survivorship bias this universe avoids.

### Late start: young instruments and long lookbacks

Normally a backtest reports from 2018-01-01 and uses earlier prices for the warm-up. If an instrument started trading too late for that (a coin listed in 2020, an ETF launched in 2017 with a 12-month lookback), or the signal needs more history than there is before 2018 (60 months of prices, for example), the strategy starts later instead: on the first session at which every instrument has `lookback` sessions of prices behind the first decision (`engine/backtest.py: report_start`). The rest of the library works the same way:
- The benchmark is compared over the same dates, and correlations use the dates two strategies share.
- The strategy page explains the later start, and the library table labels the strategy "from 2021" (or whichever year).
- At least `config.MIN_BACKTEST_YEARS` (3) years of backtest must remain, otherwise the strategy fails `data_coverage`.
- Prefer instruments with full history: one young ticker delays the whole strategy.

Intraday strategies (`"I"`) start late in the same way, counted in bars.

## 3. Rules the validator enforces (`engine/validate.py`)

| Check | What it requires |
|---|---|
| `meta_schema` | `meta.json` matches the schema and `meta.id` equals the folder name |
| `imports` | Only `math`, `numpy`, `pandas`, `engine.interface`, `__future__`, `typing` and `dataclasses` are imported |
| `forbidden_calls` | No `open`, `eval`, `exec`, `compile`, `__import__`, `input`, `getattr`/`setattr`, `print` or `globals`. No `os`, `sys`, `subprocess`, `requests`, `socket`, or introspection modules (`inspect`, `gc`, `types`, `traceback`, `weakref`, `operator`). No `np.random`, `pd.read_*`, `.to_csv`/`.to_string`/`dump`-style I/O, no `.now()`/`.today()`/`.utcnow()` and no `"now"`/`"today"` strings, no `pd.eval`/`.eval`/`.query`/`.format`, no frame, generator or traceback attributes (`f_back`, `gi_frame`, `tb_frame`, ...), no dunder attributes other than `__init__`, and no `global`. The same rules apply to names pulled in with `from numpy/pandas import ...`; `import *` is rejected |
| `interface` | `class Strategy(BaseStrategy)`; `universe` is a non-empty list of unique strings on one calendar (all crypto pairs, all supported currency pairs, or exchange-listed tickers with at most one index name, daily only); `rebalance` is D/W/M/I and equals meta; `lookback` is a positive int; intraday settings are valid for the calendar |
| `universe_matches_instruments` | `set(universe) == set(meta.instruments)` |
| `data_coverage` | Every ticker has prices from the first warm-up row onward, with no gaps. A ticker that launched too late for 2018 moves the start later (see "Late start"); it fails here only if fewer than `MIN_BACKTEST_YEARS` (3) years would remain. Forex: the rollover rates loaded. Futures: the data vault found. Index universe: loaded, lookback within its price history, and at least 97% of members priced on every session |
| `weights_sane` | On 24 real decision dates: a dict of finite floats, keys in `universe`, gross ≤ `MAX_GROSS_LEVERAGE` (2.0) |
| `deterministic` | Repeated calls with the same input return the same weights. No counters and no randomness |
| `no_input_mutation` | `prices` is unchanged after the call |

The static checks (`imports`, `forbidden_calls`) run before the file is imported, so code that fails them never executes. Each failing check prints a detail message that says what to fix.

## 4. Run it

```
.\.venv\Scripts\python -m engine.validate strategies/<id>   # first check: PASS/FAIL per check, exit 0/1 (--json for machine output)
.\.venv\Scripts\python run.py --only <id>     # dry run: validation checks + stats, writes nothing; exit 1 unless validation passed
.\.venv\Scripts\python run.py                 # full run: writes results/ for the site
.\.venv\Scripts\python -m pytest -q           # tests still pass?
```

A ticker that fails to download is dropped with a warning, and every strategy that uses it fails `data_coverage`.

`test_strategies.py` automatically runs every `strategy.py` on synthetic data and checks that universe and rebalance match `meta.json`.

## 5. Start live tracking

```
.\.venv\Scripts\python track.py
```

The first time `track.py` sees a strategy that is `active` and passes validation, it adds the strategy to `ledger/registry.json`:
- `live_start` is the last completed NYSE session.
- It gets version 1 with `from` = `live_start`, the `code_hash` (sha256 of `strategy.py` with LF line endings, first 12 hex characters) and the `settings` that also move live returns (`ledger.version_settings`: execution lag, costs, borrowing rates).
- `ledger/<id>.csv` is created with a header only. NAV is 1.0 at the close of `live_start`, holding the backtest's portfolio.

From then on, the daily GitHub Action appends one row per new session with the columns `date, version, ret, cost, nav, weights`. Each run simulates forward from the last recorded holdings; rows are never re-derived from a fresh backtest. If a day is missed (an outage) and the code is unchanged, the next run fills the missed sessions with the same frozen code. Running `track.py` twice on the same day appends nothing.

## 6. Fixing or retiring a live strategy (never rewrite history)

Ledger rows are append-only (CLAUDE.md rule 3). Never edit, delete or regenerate `ledger/*.csv`.

- **Fix a bug or change the code.** Edit `strategy.py`, check it with `python -m engine.validate strategies/<id>`, then run `track.py`. The hash changes, and the new code is never credited with a session that has already closed:
  1. Any unrecorded sessions up to the run's last completed session are appended under the OLD version, holding the last recorded weights with no trades (the old code is gone, so its trades can't be replayed).
  2. A new entry `{"version": n+1, "code_hash": ..., "from": <first session AFTER this run>, "settings": {...}}` is appended to the registry.
  3. The new code makes a forced initial decision at this run's close. It executes at the close of `from` and pays cost on the move from the recorded holdings to the new target.

  Old rows stay as they were. The site shows the live record with its version history. Describe the change in `meta.json` (`replication.deviations`) when it changes behaviour.
- **Change a setting.** A change to `EXEC_LAG` or to the costs and borrowing rates of the strategy's market in `engine/config.py` also starts a new version, the same way.
- **Change only comments or docstrings.** That still changes the hash and starts a new version. This is deliberate, because the hash is the only proof of which code produced which rows.
- **Retire.** Set `"status": "retired"` and give a `status_reason` in `meta.json`. `track.py` stops appending, the existing ledger stays as a frozen record, and run.py still backtests the code if it is valid. Retired strategies are left out of the deflated-Sharpe trial count and the correlation clusters.
- **Rename the id.** Don't, because the ledger is keyed by id. Retire the old one and add a new one.
- **Broken code.** If a live strategy fails validation or errors, `track.py` prints `NOT tracked today` and skips it. The site shows status `failed` with the error. Once it is fixed, the next run appends the missed sessions under the OLD version, holding the last recorded weights with no trades, and the fixed code starts as a new version from the session after that run (as above). The fixed code is never credited with sessions that closed while it was broken.
- **Never trades.** A strategy that takes no position in the whole backtest is shown as `failed`: its rules can never fire. Look for conditions that contradict each other and for scaling errors in a formula.
