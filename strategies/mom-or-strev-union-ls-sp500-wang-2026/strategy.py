"""Momentum OR short-term reversal union screen, long-short S&P 500.

Paper: Wang, Z., Rachev, S. T. and Fabozzi, F. J. (2026), "The Logic of Factor
Portfolios: Boolean Rules, Interactions, and Trading Costs", arXiv:2611.09834.

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each month-end decision date (point-in-time).
2. At each month-end compute for each stock with enough history:
   mom = close[t-21] / close[t-252] - 1 (12-1 momentum, skipping the last
   month, about 21 sessions), and str = close[t] / close[t-21] - 1
   (last-month return).
3. Cross-sectional ranks within the universe on that date: literal A = 1 if
   mom is in the top half (rank above median); literal B = 1 if str is in the
   bottom half (below median, so reversal-favourable).
4. Long leg: stocks with A = 1 OR B = 1. Short leg: stocks with A = 0 AND
   B = 0 (low momentum and high last-month return).
5. Weights: long leg equal-weighted summing to +0.5 of NAV, short leg
   equal-weighted summing to -0.5 of NAV, so gross exposure is 1.0 and net is
   zero. Both legs are always non-empty.
6. Rebalance at each month-end; trades execute at the next session's close.
   Stocks lacking 253 sessions of history are excluded.

Implementation notes
* close[t] is the last row, close[t-21] the row 21 sessions earlier
  (iloc[-22]) and close[t-252] the row 252 sessions earlier (iloc[-253]).
  "Enough history" (253 sessions) is read as: the window has at least 253 rows
  and the stock has a valid, positive close on all three of those dates.
  Stocks failing this are dropped before ranking.
* Ranks use pandas rank(pct=True) (ties get the average rank, which is
  deterministic). Following the extraction notes, A = pct rank of mom > 0.5
  and B = pct rank of str <= 0.5.
* If either leg is empty (should not happen with ~500 stocks), hold nothing.
* The engine's forced first decision is not a month-end; the same rule is
  applied to its latest closes.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21          # sessions skipped for momentum / last-month return window
FORMATION = 252    # momentum start offset in sessions
MIN_ROWS = FORMATION + 1
LONG_GROSS = 0.5
SHORT_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_ROWS:
            return {}
        p_now = prices.iloc[-1]
        p_skip = prices.iloc[-(SKIP + 1)]
        p_start = prices.iloc[-MIN_ROWS]

        valid = (p_now > 0) & (p_skip > 0) & (p_start > 0)
        valid = valid & p_now.notna() & p_skip.notna() & p_start.notna()
        if not valid.any():
            return {}

        mom = (p_skip[valid] / p_start[valid] - 1.0)
        rev = (p_now[valid] / p_skip[valid] - 1.0)

        lit_a = mom.rank(pct=True) > 0.5
        lit_b = rev.rank(pct=True) <= 0.5

        long_mask = lit_a | lit_b
        longs = sorted(long_mask[long_mask].index)
        shorts = sorted(long_mask[~long_mask].index)
        if not longs or not shorts:
            return {}

        w_long = LONG_GROSS / len(longs)
        w_short = -SHORT_GROSS / len(shorts)
        out: dict[str, float] = {str(t): float(w_long) for t in longs}
        out.update({str(t): float(w_short) for t in shorts})
        return out
