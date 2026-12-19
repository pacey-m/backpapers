"""Crypto volatility-spike inertia (next-day continuation).

Paper: Caporale, G. M. and Plastun, A. (2019), "Price overreactions in the
cryptocurrency market", Journal of Economic Studies. doi:10.1108/jes-09-2018-0310

Rules (meta.json "rules"):
1. Use 60-minute or one-per-day bars for BTC-USD, ETH-USD and LTC-USD, built
   from UTC calendar days. For each coin and each completed UTC day i, compute
   range R_i = (High_i - Low_i) / Low_i * 100.
2. The single daily decision time is 'close' (24:00 UTC). The order fills one
   minute later, about the next day's open.
3. At each decision, compute the mean and the sample standard deviation of R
   over the previous 30 completed UTC days, excluding the day that just ended.
   Flag the day that just ended as an overreaction if its R > mean + 1.0 * std.
4. If the day is flagged, the direction is up when Close > Open for that UTC
   day and down otherwise. Go long the coin if up and short it if down, with
   weight 1/3 of NAV per coin. Maximum gross exposure is 1.
5. If the day is not flagged, the target weight for that coin is 0.
6. The decision runs every day, so any position opened is closed at the next
   day's 'close' decision, i.e. held for one UTC day, unless the new day is
   flagged again, in which case the position is re-set to the new direction.
   Unflagged coins stay in cash.
7. No stop-loss or profit target, as in the paper. Expect to be flat in roughly
   80% of coin-days.

Implementation notes
* Bars are "1Day" (one bar per UTC day, 00:00-24:00) with open/high/low/close
  fields. At the "close" decision the bar of the day that just ended is
  complete, so it is the last row of ``prices``.
* lookback = 31 daily bars: exactly the 30 prior days for the statistics plus
  the day that just ended (the Coinbase intraday data starts 2017-12-01, which
  leaves room for no more before the first decision).
* Target weights are sent for every coin at every decision (rule 6): a coin
  flagged again in the same direction is re-set to exactly 1/3 of NAV.
* A coin is skipped (weight 0) if any of the last 31 daily bars is missing or
  NaN, any Low is not positive, or the 30-day std is not finite.
* "Down otherwise" includes Close == Open (rule 4, read literally).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 30
K_STD = 1.0
WEIGHT = 1.0 / 3.0
TICKERS = ["BTC-USD", "ETH-USD", "LTC-USD"]


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["open", "high", "low", "close"]
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {t: 0.0 for t in TICKERS}
        if len(prices) < WINDOW + 1:
            return out
        for t in TICKERS:
            o = prices["open"][t].iloc[-(WINDOW + 1):].to_numpy(dtype=float)
            h = prices["high"][t].iloc[-(WINDOW + 1):].to_numpy(dtype=float)
            lo = prices["low"][t].iloc[-(WINDOW + 1):].to_numpy(dtype=float)
            c = prices["close"][t].iloc[-(WINDOW + 1):].to_numpy(dtype=float)
            if not (np.isfinite(o).all() and np.isfinite(h).all()
                    and np.isfinite(lo).all() and np.isfinite(c).all()):
                continue
            if (lo <= 0.0).any():
                continue
            r = (h - lo) / lo * 100.0
            prev = r[:-1]
            mean = float(prev.mean())
            std = float(prev.std(ddof=1))
            if not (math.isfinite(mean) and math.isfinite(std)):
                continue
            if r[-1] > mean + K_STD * std:
                out[t] = WEIGHT if c[-1] > o[-1] else -WEIGHT
        return out
