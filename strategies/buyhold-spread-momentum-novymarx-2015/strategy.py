"""Momentum with a buy/hold spread (turnover-reduced long-short).

Paper: Novy-Marx, R. and Velikov, M. (2015), "A Taxonomy of Anomalies and
Their Trading Costs", Review of Financial Studies. doi:10.1093/rfs/hhv063

Rules (meta.json "rules"):
1. Decision date: last session of each month, using the current S&P 500
   members' adjusted closes.
2. Signal: the stock's return from 252 sessions ago to 21 sessions ago (12-1
   momentum). Drop stocks lacking this history.
3. Rank all eligible stocks by the signal and convert to percentile ranks,
   0 = worst and 1 = best.
4. Long side entry: a stock not currently held long enters when its percentile
   is at least 0.80. A stock already held long stays while its percentile is at
   least 0.60 and is sold otherwise.
5. Short side entry: a stock not currently held short enters when its
   percentile is at most 0.20. A stock already held short stays while its
   percentile is at most 0.40 and is covered otherwise.
6. A stock that leaves the index or loses its data is dropped from the book at
   that rebalance.
7. Weights: equal weight within each side. The long side totals +0.5 and the
   short side totals -0.5, so gross exposure is 1.0. If one side is empty, that
   side holds cash.
8. On the first decision date the book is empty, so the initial positions are
   the top quintile long and the bottom quintile short.

Implementation notes
* No state is kept on the strategy object (the engine forbids it). The current
  book is read from ``ctx.holdings``: a positive weight means "held long", a
  negative weight "held short". On the first decision the book is empty, so
  rules 4-5 reduce to rule 8 automatically.
* Signal = close 21 sessions before t divided by close 252 sessions before t,
  minus 1 (rows -22 and -253 of the window). Stocks with a missing or
  non-positive price at either point are ineligible; a held stock that is
  ineligible or no longer a column of ``prices`` is dropped (rule 6).
* Percentile = (rank - 1) / (n - 1) with average ranks for ties, computed among
  eligible stocks only (0.5 if only one stock is eligible).
* The extraction notes suggested skipping a month with fewer than 50 eligible
  stocks; that filter is not in meta.rules, so it is not applied. If no stock
  is eligible the book is empty (all cash).
* Each side is re-equal-weighted at every monthly decision (rule 7).
* The engine's forced first decision is not a month-end; it is treated like any
  other decision date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_GAP = 252    # signal starts 252 sessions before t
SKIP = 21         # signal ends 21 sessions before t
LONG_ENTER = 0.80
LONG_HOLD = 0.60
SHORT_ENTER = 0.20
SHORT_HOLD = 0.40
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_GAP + 1:
            return {}
        start = prices.iloc[-(LONG_GAP + 1)]
        end = prices.iloc[-(SKIP + 1)]
        valid = start.notna() & end.notna() & (start > 0) & (end > 0)
        signal = (end[valid] / start[valid] - 1.0).sort_index()
        n = len(signal)
        if n == 0:
            return {}
        if n == 1:
            pct = pd.Series(0.5, index=signal.index)
        else:
            pct = (signal.rank(method="average") - 1.0) / (n - 1)

        longs: list[str] = []
        shorts: list[str] = []
        for ticker, p in pct.items():
            held = ctx.holdings.get(ticker, 0.0)
            if held > 0:
                is_long = p >= LONG_HOLD
            else:
                is_long = p >= LONG_ENTER
            if held < 0:
                is_short = p <= SHORT_HOLD
            else:
                is_short = p <= SHORT_ENTER
            if is_long:
                longs.append(ticker)
            elif is_short:
                shorts.append(ticker)

        out: dict[str, float] = {}
        if longs:
            w = SIDE_GROSS / len(longs)
            for t in longs:
                out[t] = float(w)
        if shorts:
            w = -SIDE_GROSS / len(shorts)
            for t in shorts:
                out[t] = float(w)
        return out
