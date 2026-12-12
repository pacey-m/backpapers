"""Cross-asset rebalancing premium spread (rebalanced minus buy-and-hold).

Paper: Andreev, M. A. and Howden, J. (2026), "Non-Extractability of the
Rebalancing Premium", SSRN working paper. doi:10.2139/ssrn.7718659

Rules (meta.json "rules"):
1. Universe: SPY, EFA, EEM, IEF, TLT, VNQ, GLD, DBC (N = 8). Target weight of
   the rebalanced leg: 1/8 for each ETF.
2. Anchor date: the last session of the previous calendar year. On each
   month-end decision date t, compute the buy-and-hold weight of each ETF i:
   raw_i = (1/8) * P_i(t) / P_i(anchor), where P is the adjusted close, and
   w_BH_i = raw_i / sum_j raw_j.
3. Target weight of each ETF: w_i = 1/8 - w_BH_i. The portfolio is long the
   rebalanced equal-weight basket and short the buy-and-hold basket, so the
   weights sum to zero.
4. At the first month-end of each year (January), the anchor is the December
   year-end close. The buy-and-hold leg is therefore reset to equal weights
   once a year, and the January weights are generally small but non-zero.
5. No scaling or leverage: gross exposure is sum |w_i|, which is typically a
   few percent of NAV. The remaining capital is uninvested cash and earns
   nothing.
6. Rebalance at every month-end. Trades execute at the next session's close
   under the engine's standard rules.

Implementation notes
* The anchor is the last row of ``prices`` whose calendar year is earlier than
  the decision date's year. If an ETF has no price on that row, its first
  available price after the anchor is used instead.
* If no previous-year session is in the window, or a price is missing or
  non-positive, the strategy returns zero weights (all cash).
* lookback = 300 sessions always covers the previous year-end (at most about
  253 sessions back at a December month-end), including on the forced first
  decision in late December 2017, whose anchor is the 2016 year-end.
* Weights are not normalised: they sum to zero by construction.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_ASSETS = 8
EQUAL_WEIGHT = 1.0 / N_ASSETS


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "IEF", "TLT", "VNQ", "GLD", "DBC"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        year = ctx.date.year
        before = prices.index.year < year
        if not before.any():
            return flat
        anchor_pos = int(before.nonzero()[0][-1])
        # Price on the anchor date, or the first available price after it.
        anchor_px = prices.iloc[anchor_pos:].bfill().iloc[0]
        now_px = prices.iloc[-1]

        raw = {}
        for t in self.universe:
            p0 = float(anchor_px[t])
            p1 = float(now_px[t])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0 or p1 <= 0.0:
                return flat
            raw[t] = EQUAL_WEIGHT * p1 / p0
        total = sum(raw.values())
        if not math.isfinite(total) or total <= 0.0:
            return flat
        return {t: float(EQUAL_WEIGHT - raw[t] / total) for t in self.universe}
