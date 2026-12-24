"""Overnight gap reversal in US sector ETFs (long-short, -OVN 126d).

Paper: Zhao, S. (2026), "The Overnight Gap Reversal Anomaly in US Equity
Sectors: Microstructure Evidence, Multi-Factor Alpha, and Portable Alpha
Integration with Multi-Asset Risk Parity (2000-2026)", Zenodo.
doi:10.5281/zenodo.25434509

Rules (meta.json "rules"):
1. Use daily bars (one bar per day: open and close) for the nine sector ETFs.
   The overnight return of day t is open_t / close_(t-1) - 1.
2. Decision times: the function is called at the close (last bar) of each
   session but acts only on the last US trading session of each month; on
   other days it returns no change.
3. On a decision day, compute for each ETF the cumulative overnight return over
   the last 126 sessions (the sum of the daily overnight log-returns, or
   equivalently the product of 1 + overnight return, minus 1), using the 126
   overnight returns up to and including that day.
4. Rank the nine ETFs by this value. Go long the 3 with the lowest values
   (overnight laggards), each at weight +1/6. Go short the 3 with the highest
   values (overnight winners), each at weight -1/6. Net exposure is zero and
   gross exposure is 1.0.
5. Orders fill at the next session's open (the engine's fill after a close
   decision). Hold until the next month-end decision, then re-rank and
   re-weight fully.
6. No cash earns interest; the long and short legs are self-financing.

Implementation notes
* Intraday mode with 1-day bars, fields open and close, one decision at
  "close" (which the engine fills at the next session's open). At that
  decision the day's bar is complete, so it is the last row of ``prices``.
* The month-end test uses ``ctx.is_month_end``. The engine's forced first
  decision is not a month-end, so it returns no change like any other day.
* The ranking uses the sum of overnight log-returns (same ordering as the
  compounded return). 126 overnight returns need 127 daily bars; if fewer
  bars are available, or any value in the window is missing, the decision
  is skipped (no change).
* Ties are broken by ticker order (alphabetical universe order) in both legs.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 126
N_LEG = 3
LEG_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["open", "close"]
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not ctx.is_month_end:
            return None
        if len(prices) < WINDOW + 1:
            return None

        opens = prices["open"][self.universe]
        closes = prices["close"][self.universe]
        overnight = np.log(opens / closes.shift(1)).iloc[-WINDOW:]
        if overnight.isna().to_numpy().any():
            return None
        score = overnight.sum()

        values = {t: float(score[t]) for t in self.universe}
        if not all(math.isfinite(v) for v in values.values()):
            return None

        longs = sorted(self.universe, key=lambda t: (values[t], t))[:N_LEG]
        shorts = sorted(self.universe, key=lambda t: (-values[t], t))[:N_LEG]

        out = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = LEG_WEIGHT
        for t in shorts:
            out[t] = -LEG_WEIGHT
        return out
