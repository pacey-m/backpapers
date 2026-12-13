"""Crypto majors 30-day time-series momentum sleeve.

Paper: Andreev, M. A. and Howden, J. (2026), "Anatomy of a Trend Sleeve's
Drawdown", SSRN working paper. doi:10.2139/ssrn.7718839

Rules (meta.json "rules"):
1. The universe is BTC-USD, ETH-USD, XRP-USD, LTC-USD and BCH-USD. Each coin
   has a fixed slot of 1/5 = 20% of NAV.
2. Rebalance daily on the 24/7 crypto calendar.
3. On each decision date, compute each coin's trailing 30-day return: today's
   close divided by the close 30 sessions (days) earlier, minus 1.
4. If the 30-day return is strictly positive, set that coin's target weight to
   20%. Otherwise set it to 0.
5. The weight of a coin whose slot is off stays in cash, earning nothing.
   Capital is not redistributed to the remaining coins, so total exposure is
   between 0% and 100% of NAV.
6. Long-only, with no leverage and no shorting.
7. No crash-state overlay is applied.

Implementation notes
* Crypto sessions are UTC calendar days, so "30 days earlier" is 30 rows back:
  close[t] / close[t-30] - 1, which needs 31 rows. lookback = 40 leaves margin.
* A coin whose return cannot be computed (missing, NaN or non-positive past
  close) gets weight 0.
* Rule 2 says to rebalance daily and rule 4 sets the target weight on every
  decision date, so the full target vector (exactly 0.20 or 0.0 per coin) is
  returned every day. The engine trades any drift back to 20%. The extraction
  notes allowed "no change" when the set of active coins is unchanged. That
  option is not used, because it would let slots drift away from the 20% that
  the rules state.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_DAYS = 30
SLOT = 0.20


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        enough = len(prices) >= MOMENTUM_DAYS + 1
        for t in self.universe:
            w = 0.0
            if enough and t in prices.columns:
                now = float(prices[t].iloc[-1])
                past = float(prices[t].iloc[-(MOMENTUM_DAYS + 1)])
                if math.isfinite(now) and math.isfinite(past) and past > 0.0:
                    if now / past - 1.0 > 0.0:
                        w = SLOT
            out[t] = w
        return out
