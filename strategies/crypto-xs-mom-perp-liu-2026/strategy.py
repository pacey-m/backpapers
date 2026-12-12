"""Weekly cross-sectional crypto momentum (perpetual-universe proxy).

Paper: Liu, C. (2026), "What Funding Does to Crypto Factor Returns: Evidence
from Perpetual Futures", SSRN working paper. doi:10.2139/ssrn.7736138

Rules (meta.json "rules"):
1. Universe: the 17 listed crypto pairs on the 24/7 UTC calendar.
2. Rebalance on the last session of each week, i.e. the Sunday daily close at
   24:00 UTC.
3. On each rebalance date, compute each coin's 28-day return as
   close(t) / close(t-28 days) - 1. Use only coins with valid closes on both
   days and at every day in between.
4. If fewer than 8 coins are eligible, hold no positions (all weights 0).
5. Rank the eligible coins by 28-day return. The 4 highest form the long leg
   and the 4 lowest form the short leg.
6. Weight each long coin +0.125 and each short coin -0.125. Gross exposure is
   1.0 and net exposure is 0.
7. All other coins get weight 0. Hold the positions until the next weekly
   rebalance.

Implementation notes
* Crypto runs on the 24/7 calendar, so 28 rows of ``prices`` are 28 calendar
  days: the return uses the last row (t) and the row 28 days earlier, and a
  coin is eligible only if all 29 closes in that window are valid (non-NaN and
  positive).
* Ties in the 28-day return are broken by ticker in alphabetical order (the
  alphabetically earlier ticker ranks first in both the long and the short
  sort), so the result is deterministic.
* rebalance = "W" (Sunday on the crypto calendar). The engine's forced first
  decision is not a Sunday; the same rule is applied there.
* lookback = 35 days; only the last 29 rows are used.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_DAYS = 28
MIN_ELIGIBLE = 8
LEG_SIZE = 4
LEG_WEIGHT = 0.125


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
        "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
        "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
    ]
    rebalance = "W"
    lookback = 35

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < MOM_DAYS + 1:
            return out
        window = prices.iloc[-(MOM_DAYS + 1):]

        returns: dict[str, float] = {}
        for t in self.universe:
            if t not in window.columns:
                continue
            col = window[t]
            if col.isna().any() or not bool((col > 0).all()):
                continue
            r = float(col.iloc[-1]) / float(col.iloc[0]) - 1.0
            if math.isfinite(r):
                returns[t] = r

        if len(returns) < MIN_ELIGIBLE:
            return out

        longs = sorted(returns, key=lambda t: (-returns[t], t))[:LEG_SIZE]
        shorts = sorted(returns, key=lambda t: (returns[t], t))[:LEG_SIZE]
        for t in longs:
            out[t] = LEG_WEIGHT
        for t in shorts:
            out[t] = -LEG_WEIGHT
        return out
