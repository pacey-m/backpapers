"""Commodity ETFs: long overnight, short daytime.

Paper: Wu, Z. and Pinsky, E. (2026), "Overnight and Daytime Returns in Commodity
ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing?",
Commodities 5, 40 (volume and article number as implied by the DOI).
doi:10.3390/commodities5040026

Rules (meta.json "rules"):
1. Universe: DBA, DBB, DBC, DBE, DBO, DBP, GLD, SLV and USO. Each fund gets a
   fixed slice of 1/9 of NAV (our choice: the paper tests each fund on its own,
   and we combine them in equal weights). There is no signal: the same positions
   are taken every NYSE session.
2. Overnight leg: one minute before each regular close (including early closes),
   set each fund's target weight to +1/9, so the order fills at the close. The
   long position is held until the next session's open.
3. Daytime leg: at each regular close, set each fund's target weight to -1/9.
   The order fills at the next session's open, turning the long into a short
   that is held until the overnight leg's order fills at that day's close.
4. At every trade the positions are reset to exactly +1/9 or -1/9 of current
   NAV, which includes the rebalancing a constant short target needs. Gross
   exposure is 100%, net long overnight and net short during the day. No
   filters, stops or volatility scaling.

Implementation notes
* Two decisions a session: "close-1" (long, fills at the close) and "close"
  (short, fills at the next open). ``ctx.is_close`` tells them apart. Both are
  relative to the close, so early-close days work.
* Full target weights are returned at every decision, never "no change", so
  drifted positions are reset.
* A fund has a "usable price" if it has at least one finite, positive 1-minute
  close among the last 30 bars up to the decision (so a thinly traded fund is
  not dropped just because one minute is empty). Otherwise its weight is 0 and
  the other funds stay at 1/9 (no redistribution).
* No warm-up is needed: the first position is whichever leg comes first.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FUNDS = ["DBA", "DBB", "DBC", "DBE", "DBO", "DBP", "GLD", "SLV", "USO"]
SLICE = 1.0 / 9.0
PRICE_BARS = 30


class Strategy(BaseStrategy):
    universe = list(FUNDS)
    rebalance = "I"
    bar = "1Min"
    decision_times = ["close-1", "close"]
    lookback = PRICE_BARS
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # At the close: short for the coming daytime. One minute before: long overnight.
        target = -SLICE if ctx.is_close else SLICE
        closes = prices[self.universe].to_numpy(dtype=float)
        usable = (np.isfinite(closes) & (closes > 0.0)).any(axis=0)
        return {ticker: (target if ok else 0.0) for ticker, ok in zip(self.universe, usable)}
