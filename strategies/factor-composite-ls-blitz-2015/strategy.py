"""Momentum, low-volatility and reversal-value composite long-short (S&P 500).

Paper: Blitz, D. C. (2015), "Factor Investing Revisited", The Journal of Index
Investing 6(2). doi:10.3905/jii.2015.6.2.007

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide on the last session
   of each month.
2. Momentum signal M: total return from 252 sessions ago to 21 sessions ago
   (12-1 month return, skipping the latest month).
3. Low-volatility signal L: minus the standard deviation of daily returns over
   the last 252 sessions.
4. Value-proxy signal V: minus the total return from 480 sessions ago to 252
   sessions ago (long-term reversal, a price-only stand-in for value).
5. Drop stocks lacking enough history for any of the three signals.
6. For each signal, convert to cross-sectional percentile ranks (0 to 1) across
   the eligible stocks, then average the three ranks with equal weight to get
   the composite score.
7. Go long the top 20% of stocks by composite score at equal weight, with total
   long weight +0.5. Go short the bottom 20% at equal weight, with total short
   weight -0.5. Gross exposure is 1.0 and net exposure is 0.
8. Hold until the next month-end rebalance and recompute. Trades execute at the
   next session's close, as the engine does by default.

Implementation notes
* The last row of ``prices`` is the decision date t; "k sessions ago" is
  ``iloc[-(k + 1)]``. lookback = 481 rows gives the price 480 sessions ago.
* Eligible stocks have prices 480, 252 and 21 sessions ago and today, and all of
  the last 253 prices (so the volatility uses a full 252 daily returns).
* Percentile ranks use pandas ``rank(pct=True)`` (average method for ties) over
  the eligible stocks only.
* The bucket size is floor(20% of eligible stocks). Ties in the composite score
  are broken by ticker (alphabetical) for determinism.
* Following the extraction notes, if fewer than 50 stocks are eligible the
  portfolio is flat (empty weights).
* The engine's forced first decision is not a month-end; it is treated like a
  rebalance date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_START = 252     # sessions ago
MOM_END = 21        # sessions ago
VOL_WINDOW = 252    # daily returns
REV_START = 480     # sessions ago
REV_END = 252       # sessions ago
QUANTILE = 0.20
SIDE_WEIGHT = 0.5
MIN_ELIGIBLE = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = REV_START + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < REV_START + 1:
            return {}

        p_now = prices.iloc[-1]
        p_mom_start = prices.iloc[-(MOM_START + 1)]
        p_mom_end = prices.iloc[-(MOM_END + 1)]
        p_rev_start = prices.iloc[-(REV_START + 1)]
        p_rev_end = prices.iloc[-(REV_END + 1)]

        recent = prices.iloc[-(VOL_WINDOW + 1):]
        rets = (recent / recent.shift(1) - 1.0).iloc[1:]
        full_vol_hist = recent.notna().all(axis=0)

        eligible = (
            p_now.notna() & p_mom_start.notna() & p_mom_end.notna()
            & p_rev_start.notna() & p_rev_end.notna() & full_vol_hist
            & (p_mom_start > 0) & (p_rev_start > 0)
        )
        cols = eligible[eligible].index
        if len(cols) < MIN_ELIGIBLE:
            return {}

        mom = p_mom_end[cols] / p_mom_start[cols] - 1.0
        low_vol = -rets[cols].std(ddof=1)
        value = -(p_rev_end[cols] / p_rev_start[cols] - 1.0)

        signals = pd.DataFrame({"M": mom, "L": low_vol, "V": value})
        signals = signals.replace([float("inf"), float("-inf")], float("nan")).dropna()
        if len(signals) < MIN_ELIGIBLE:
            return {}

        composite = signals.rank(pct=True).mean(axis=1).sort_index()
        n_bucket = int(math.floor(QUANTILE * len(composite)))
        if n_bucket < 1:
            return {}

        longs = composite.sort_values(ascending=False, kind="mergesort").index[:n_bucket]
        shorts = composite.sort_values(ascending=True, kind="mergesort").index[:n_bucket]

        w_long = SIDE_WEIGHT / n_bucket
        w_short = -SIDE_WEIGHT / n_bucket
        out: dict[str, float] = {str(t): float(w_long) for t in longs}
        out.update({str(t): float(w_short) for t in shorts})
        return out
