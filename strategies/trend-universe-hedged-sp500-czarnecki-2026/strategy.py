"""Point-in-time equity trend following hedged against the index.

Paper: Czarnecki, M. (2026), "Historical universe contamination in an adaptive
trend-following backtest: Evidence from Australian equities", Finance Research
Open. doi:10.1016/j.finr.2026.100209

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time).
   Decisions are made on the last session of each month.
2. For each member with at least 200 sessions of history, compute the
   200-session simple moving average (SMA200) and the 50-session simple moving
   average (SMA50) of adjusted closes.
3. A stock qualifies as trending if its close is above SMA200 and SMA50 is
   above SMA200.
4. Long book: equal weight across all qualifying stocks, with total long
   exposure of 1.0 (each weight = 1/N, with a maximum of 5% per stock). If the
   cap makes fewer than 20 qualifying stocks bind, the unallocated long
   exposure stays in cash.
5. If fewer than 10 stocks qualify, hold no long book and no hedge (all cash).
6. Hedge: short SPY with a weight equal to minus the total long exposure
   actually invested, so the book is roughly dollar-neutral.
7. Gross exposure is therefore at most 2.0. Uninvested cash earns nothing.
   Targets are rebalanced monthly and trades execute at the next session's
   close.

Implementation notes
* Rule 4 is read as: each qualifying stock gets min(1/N, 0.05). With N >= 20
  the long book is fully invested at 1/N each; with 10 <= N < 20 each stock
  gets 5% and the rest of the long exposure sits in cash.
* SPY is the hedge only and is never part of the long book.
* "At least 200 sessions of history" means a full, NaN-free set of 200 closes
  in the last 200 rows of the window; stocks with any NaN there are skipped.
* SMA200 and SMA50 include the decision date's close.
* If SPY has no price on the decision date the hedge cannot be placed, so the
  strategy holds nothing (all cash).
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
LONG_WINDOW = 200
SHORT_WINDOW = 50
MAX_WEIGHT = 0.05
MIN_QUALIFYING = 10


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 250

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if HEDGE not in prices.columns or len(prices) < LONG_WINDOW:
            return {}
        spy_close = prices[HEDGE].iloc[-1]
        if not (isinstance(spy_close, float) or isinstance(spy_close, int)) or not math.isfinite(float(spy_close)):
            return {}

        stocks = prices.drop(columns=[HEDGE])
        window = stocks.iloc[-LONG_WINDOW:]
        complete = window.columns[window.notna().all()]
        window = window[complete]

        sma200 = window.mean()
        sma50 = window.iloc[-SHORT_WINDOW:].mean()
        close = window.iloc[-1]

        trending = (close > sma200) & (sma50 > sma200)
        picks = sorted(str(t) for t in trending.index[trending])
        n = len(picks)
        if n < MIN_QUALIFYING:
            return {}

        w = min(1.0 / n, MAX_WEIGHT)
        out: dict[str, float] = {t: float(w) for t in picks}
        out[HEDGE] = -float(math.fsum(out.values()))
        return out
