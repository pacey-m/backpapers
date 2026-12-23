"""Weekly Supertrend 'All Three Up' size-index trend filter.

Paper: Agrawal, A. (2026), "Can a Weekly Trend Strategy Beat Buy and Hold on
Indian Equity Indices? Evidence from Data Between January 2017 and July 2026",
Zenodo. doi:10.5281/zenodo.23911438

Rules (meta.json "rules"):
1. Decide on the last session of each week. Build weekly closes (last session
   close of each week) for SPY, MDY and IWM from the available history.
2. For each ETF compute a close-only weekly Supertrend with period 35 and
   multiple 3. True range for week t is |close_t - close_{t-1}|. ATR is the
   Wilder-smoothed average: the first value is the mean of the first 35 true
   ranges, then ATR_t = (ATR_{t-1}*34 + TR_t)/35.
3. Basic upper band = close + 3*ATR and basic lower band = close - 3*ATR (the
   close stands in for the high-low midpoint). Final upper band = basic upper
   if it is below the previous final upper or the previous close was above the
   previous final upper; otherwise the previous final upper. Final lower band =
   basic lower if it is above the previous final lower or the previous close
   was below the previous final lower; otherwise the previous final lower.
4. Trend state: start in an uptrend. If in a downtrend and the weekly close
   exceeds the previous final upper band, switch to uptrend. If in an uptrend
   and the weekly close is below the previous final lower band, switch to
   downtrend. An ETF is 'up' when its state is uptrend. Run the recursion over
   all available weekly history in the window.
5. If all three ETFs are up on the decision date, set target weights SPY 13.5%,
   MDY 27%, IWM 49.5% (10% stays in cash, earning nothing). If any one is down,
   set all weights to 0 (100% cash). Never short, no leverage.
6. Positions are held between weekly decisions.

Implementation notes
* Weekly closes are the last close of each calendar week in the window
  (``to_period("W")``). The decision date's close is the last row, so it is the
  current week's close. (The engine's forced initial decision is usually not a
  week-end; there the latest close stands in for the week's close.)
* The recursion is recomputed from scratch on every call over the window
  (lookback = 700 sessions, about 140 weeks). It starts on the first week with
  an ATR (the 36th weekly close): final bands = basic bands, state = uptrend.
* Fewer than 36 weekly closes for any ETF, or missing data: hold cash.
* At every weekly decision the target weights are re-sent, so drift is
  rebalanced back to the targets each week (simplest reading of "set target
  weights").
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PERIOD = 35
MULTIPLE = 3.0
TARGET = {"SPY": 0.135, "MDY": 0.27, "IWM": 0.495}


def _is_up(weekly: np.ndarray) -> bool | None:
    """Close-only Supertrend state on the last weekly close (None if too short)."""
    n = len(weekly)
    if n < PERIOD + 1:
        return None
    tr = np.abs(np.diff(weekly))  # tr[i] is the true range of week i+1
    start = PERIOD  # first week with an ATR
    atr = float(tr[:PERIOD].mean())
    final_upper = weekly[start] + MULTIPLE * atr
    final_lower = weekly[start] - MULTIPLE * atr
    up = True
    for t in range(start + 1, n):
        atr = (atr * (PERIOD - 1) + float(tr[t - 1])) / PERIOD
        close, prev_close = float(weekly[t]), float(weekly[t - 1])
        basic_upper = close + MULTIPLE * atr
        basic_lower = close - MULTIPLE * atr
        prev_upper, prev_lower = final_upper, final_lower
        if basic_upper < prev_upper or prev_close > prev_upper:
            final_upper = basic_upper
        else:
            final_upper = prev_upper
        if basic_lower > prev_lower or prev_close < prev_lower:
            final_lower = basic_lower
        else:
            final_lower = prev_lower
        if not up and close > prev_upper:
            up = True
        elif up and close < prev_lower:
            up = False
    return up


class Strategy(BaseStrategy):
    universe = ["SPY", "MDY", "IWM"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}
        for ticker in self.universe:
            if ticker not in prices.columns:
                return cash
            series = prices[ticker].dropna()
            if series.empty or not np.isfinite(series.to_numpy()).all():
                return cash
            weekly = series.groupby(series.index.to_period("W")).last()
            if _is_up(weekly.to_numpy(dtype=float)) is not True:
                return cash
        return {t: float(w) for t, w in TARGET.items()}
