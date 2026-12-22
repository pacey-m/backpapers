"""HEAVY-style volatility timing on Treasury, gold and crude futures.

Paper: Shephard, N. and Sheppard, K. (2010), "Realising the future: forecasting
with high-frequency-based volatility (HEAVY) models", Journal of Applied
Econometrics. doi:10.1002/jae.1158
(The paper is a forecasting paper; the timing rule below is Backpapers' own.)

Rules (meta.json "rules"):
1. Universe: ZN=F, GC=F, CL=F. Each market is handled separately with a nominal
   slice of 1/3 of NAV.
2. For each market compute daily close-to-close returns r_t from the
   back-adjusted futures series.
3. The realised-measure proxy is RM_t = r_t squared (daily data only, no
   intraday data).
4. Variance forecast recursion: h_{t+1} = (1 - a - b) * L + a * RM_t + b * h_t,
   with a = 0.20, b = 0.75. L is the expanding mean of RM over all available
   history, using at least 250 sessions and capped at the 700-session window.
   Initialise h with the mean of RM over the first 60 sessions of the window.
5. Run the recursion across the whole available history window up to and
   including the decision date, to get a forecast series h.
6. Each day, compare today's forecast h_{t+1} with the median of the last 252
   forecast values. If it is below the median, target weight +1/3 for that
   market; otherwise target weight 0.
7. Rebalance daily. Weights are never negative. Total gross exposure is at
   most 1. Uncovered capital stays in cash earning nothing.
8. The strategy is expected to be flat in each market roughly half of the time.

Implementation notes
* The recursion is recomputed from scratch on the 700-row window at every
  decision (no state kept). Only returns are used, never price levels, because
  the futures series are back-adjusted.
* L is read as a time-varying expanding mean: at step t, L_t is the mean of
  RM over the window up to and including t (so no forecast uses later data).
  A forecast counts as valid only once L_t rests on at least 250 RM values.
* h is initialised (h_0, the forecast for the first return) with the mean RM of
  the first 60 returns of the window, then the recursion runs over every return.
* "The last 252 forecast values" are the last 252 valid forecasts including
  today's. At least 60 valid forecasts (about 310 sessions of history) are
  required; otherwise that market's weight is 0. "Below" is strict.
* Daily rebalancing: the target weights are returned every session, so a held
  slice is reset to 1/3 of NAV each day, as the rules state.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

A = 0.20
B = 0.75
INIT_WINDOW = 60
MIN_L_OBS = 250
MEDIAN_WINDOW = 252
MIN_FORECASTS = 60
SLICE = 1.0 / 3.0


def _forecast_below_median(close: pd.Series) -> bool:
    """True if today's HEAVY-style forecast is strictly below its trailing median."""
    rets = close.dropna().pct_change().dropna().to_numpy(dtype=float)
    rets = rets[np.isfinite(rets)]
    n = len(rets)
    if n < MIN_L_OBS + MIN_FORECASTS - 1 or n < INIT_WINDOW:
        return False
    rm = rets ** 2
    expanding_l = np.cumsum(rm) / np.arange(1, n + 1)
    h = float(rm[:INIT_WINDOW].mean())
    forecasts = np.empty(n)
    for t in range(n):
        h = (1.0 - A - B) * expanding_l[t] + A * rm[t] + B * h
        forecasts[t] = h  # forecast h_{t+1} made at the close of t
    valid = forecasts[MIN_L_OBS - 1:]
    if len(valid) < MIN_FORECASTS:
        return False
    recent = valid[-MEDIAN_WINDOW:]
    today = recent[-1]
    if not np.isfinite(today):
        return False
    return bool(today < float(np.median(recent)))


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            out[t] = SLICE if _forecast_below_median(prices[t]) else 0.0
        return out
