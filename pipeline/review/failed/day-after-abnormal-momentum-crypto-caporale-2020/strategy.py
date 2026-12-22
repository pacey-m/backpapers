"""Day-after momentum following abnormal daily returns in BTC, ETH and LTC.

Paper: Caporale, G. M. and Plastun, A. (2020), "Momentum effects in the
cryptocurrency market after one-day abnormal returns", Financial Markets and
Portfolio Management 34, 251-266. doi:10.1007/s11408-020-00357-1

Rules (meta.json "rules"):
1. Use intraday mode (rebalance I) with daily bars. The only decision time is
   'close' (24:00 UTC), and orders fill one minute later, about the start of
   the next UTC day.
2. For each coin, take the daily close-to-close return of the day that just
   ended as a proxy for the open-to-close return (the crypto market is 24/7,
   so open equals the previous close). Call it R.
3. Compute the mean m and the population standard deviation s of daily returns
   over the 90 days before the day just ended, excluding that day.
4. Set k = 2 for BTC-USD and k = 1.5 for ETH-USD and LTC-USD.
5. Positive abnormal day: R > m + k*s. Negative abnormal day: R < m - k*s.
6. Direction for the next day: for LTC, long after a positive abnormal day and
   short after a negative one. For BTC, short after a positive abnormal day
   (contrarian) and short after a negative one (momentum). For ETH, long after
   a positive abnormal day (momentum) and long after a negative one
   (contrarian).
7. Each coin's target weight is +1/3 (long), -1/3 (short) or 0 (no abnormal
   day), so gross exposure is at most 1.
8. At the next 'close' decision the position is re-evaluated from scratch: the
   old position is closed and the new day's signal applies, so a coin with a
   fresh abnormal day is held again and otherwise goes flat. Each trade
   therefore lasts one day.

Implementation notes
* At the "close" decision the daily bar ending at 24:00 UTC is complete, so the
  last row of ``prices`` is the close of the day that just ended.
* R is the last daily return; m and s (ddof=0) use the 90 daily returns before
  it. A coin with fewer than 90 prior returns (or any NaN in them) is flat.
* Every decision returns the full target for all three coins. Re-evaluating
  "from scratch" is implemented as setting the new target weight; when a coin
  keeps the same direction, the engine trades only the difference to the
  target rather than literally closing and reopening the position.
* lookback = 120 daily bars (92 prices are needed for 91 returns).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 90
WEIGHT = 1.0 / 3.0
K = {"BTC-USD": 2.0, "ETH-USD": 1.5, "LTC-USD": 1.5}
# (direction after a positive abnormal day, direction after a negative one)
DIRECTION = {
    "BTC-USD": (-1.0, -1.0),
    "ETH-USD": (1.0, 1.0),
    "LTC-USD": (1.0, -1.0),
}


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    lookback = 120
    decision_times = ["close"]
    bar = "1Day"
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = 0.0
            if t not in prices.columns:
                continue
            rets = prices[t].pct_change().iloc[1:]
            if len(rets) < WINDOW + 1:
                continue
            r = float(rets.iloc[-1])
            past = rets.iloc[-(WINDOW + 1):-1]
            if past.isna().any() or not math.isfinite(r):
                continue
            m = float(past.mean())
            s = float(past.std(ddof=0))
            if not (math.isfinite(m) and math.isfinite(s)):
                continue
            up_dir, down_dir = DIRECTION[t]
            if r > m + K[t] * s:
                out[t] = up_dir * WEIGHT
            elif r < m - K[t] * s:
                out[t] = down_dir * WEIGHT
        return out
