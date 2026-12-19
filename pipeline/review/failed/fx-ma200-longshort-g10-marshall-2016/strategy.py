"""G10 currency pairs 200-day moving average long/short.

Paper: Marshall, B. R., Nguyen, N. H. and Visaltanachoti, N. (2016), "Time
series momentum and moving average trading rules", Quantitative Finance.
doi:10.1080/14697688.2016.1205209

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, USD_JPY, AUD_USD, USD_CAD, USD_CHF, NZD_USD.
2. On the last session of each week, compute for each pair the simple moving
   average of the last 200 weekday daily closes, including the decision-date
   close.
3. Signal = +1 if the latest close is above the moving average, -1 if it is
   below (if equal, or the history is shorter than 200 sessions, use 0).
4. Weight of each pair = signal / 7, so each pair gets 1/7 of NAV long or
   short. Gross exposure is at most 1.
5. Hold the weights until the next weekly decision. Rollover (interest carry)
   is earned or paid by the engine automatically.

Implementation notes
* Forex runs on the 24/5 calendar: every weekday is a session, so the last 200
  rows of ``prices`` are the last 200 weekday closes, including the decision
  date's close. ``rebalance = "W"`` decides on Fridays (plus the engine's one
  forced initial decision, which uses the same rule).
* A pair with fewer than 200 valid (non-NaN) closes in the window, or a NaN
  latest close, gets signal 0.
* The signal is on spot prices only; carry is not part of the signal (the
  engine credits or debits rollover on open positions).
* lookback = 220 weekdays, comfortably more than the 200 needed.
* The computation is a single vectorised numpy pass over the last 200 rows,
  with no per-row loops.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MA_WINDOW = 200
N_PAIRS = 7


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY", "AUD_USD", "USD_CAD", "USD_CHF", "NZD_USD"]
    rebalance = "W"
    lookback = 220

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < MA_WINDOW:
            return out
        cols = [t for t in self.universe if t in prices.columns]
        if not cols:
            return out
        window = prices[cols].iloc[-MA_WINDOW:].to_numpy(dtype=float)
        valid = np.isfinite(window).all(axis=0)
        sma = window.mean(axis=0)
        close = window[-1]
        for i, t in enumerate(cols):
            if not valid[i]:
                continue
            if close[i] > sma[i]:
                out[t] = 1.0 / N_PAIRS
            elif close[i] < sma[i]:
                out[t] = -1.0 / N_PAIRS
        return out
