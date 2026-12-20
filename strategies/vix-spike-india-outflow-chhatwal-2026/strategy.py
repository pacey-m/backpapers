"""VIX-spike flight-to-safety: short India vs US after global fear spikes.

Paper: Chhatwal, H. (2026), "Behavioral Dimensions of FPI: Do Global Risk
Sentiments Influence Indian Inflows?", DIAS Technology Review.
https://journalskart.com/journals/dias-technology-review/article/view/1350
(The paper is an econometric study; the trading rule is our own translation.)

Rules (meta.json "rules"):
1. Decide on the last session of each week, using weekly closes (last session
   of the week) of ^VIX.
2. Compute the weekly log change of ^VIX: dv_t = ln(VIX_t / VIX_{t-1}), with
   t-1 the prior week's close.
3. Compute the mean and standard deviation of dv over the previous 52 weekly
   observations, excluding the current week. The z-score is
   z_t = (dv_t - mean) / std.
4. If z_t > 1.0 (a fear spike), set target weights to INDA = -0.5 and
   SPY = +0.5 for the next week.
5. Otherwise hold cash: all weights are 0.
6. The ^VIX weight is always 0. Gross exposure is at most 1.0.
7. Expect to be in a position roughly 15-20% of weeks and in cash the rest of
   the time.

Implementation notes
* Weekly closes are the last ^VIX close of each calendar week in the window.
  The decision date's close is the last row, so it is the current week's close.
  (The engine's forced initial decision is not a week-end; there the latest
  close stands in for the current week's close.)
* The standard deviation is the sample standard deviation (ddof=1, the pandas
  default) of the 52 prior weekly log changes.
* 54 weekly closes are needed (53 log changes: 52 prior + the current one).
  With fewer, or a zero/undefined std, or a missing INDA/SPY price on the
  decision date, the strategy holds cash.
* Each week's decision fully resets the position, so the "one week" holding
  period is the weekly rebalance itself. ^VIX is a signal only.
* lookback = 300 sessions (about 60 weeks) covers the 54 weekly closes.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
WINDOW_WEEKS = 52
Z_THRESHOLD = 1.0
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["INDA", "SPY", "^VIX"]
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"INDA": 0.0, "SPY": 0.0, VIX: 0.0}

        last = prices.iloc[-1]
        if pd.isna(last["INDA"]) or pd.isna(last["SPY"]) or pd.isna(last[VIX]):
            return flat

        vix = prices[VIX].dropna()
        weekly = vix.groupby(vix.index.to_period("W")).last()
        if len(weekly) < WINDOW_WEEKS + 2 or (weekly <= 0).any():
            return flat

        dv = np.log(weekly / weekly.shift(1)).dropna()
        if len(dv) < WINDOW_WEEKS + 1:
            return flat

        current = float(dv.iloc[-1])
        history = dv.iloc[-(WINDOW_WEEKS + 1):-1]
        mean = float(history.mean())
        std = float(history.std())
        if not math.isfinite(std) or std <= 0.0 or not math.isfinite(current):
            return flat

        z = (current - mean) / std
        if z > Z_THRESHOLD:
            return {"INDA": -LEG_WEIGHT, "SPY": LEG_WEIGHT, VIX: 0.0}
        return flat
