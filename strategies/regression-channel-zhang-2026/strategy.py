"""Rising regression channel bought at its lower band.

Paper: Zhang, H. (2026), "Testing the Premises Behind Popular Technical-Analysis
Scripts under Pre-Registration". arXiv:2612.02302

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM, NVDA, AAPL, MSFT, AMZN, GOOGL, META, TSLA and AVGO,
   on daily bars (regular-hours open, high, low, close).
2. Decide once per session at the close, using only daily bars up to and
   including that session. Positions chosen there are bought at the next
   session's open.
3. Trend filter, per name: fit an ordinary least-squares line of the last 20
   daily closes (including the decision session's) on the time index 0 to 19
   (raw closes, not log closes). The name passes only if the slope is strictly
   positive and the R-squared of the fit is strictly greater than 0.5.
4. Channel position, per name: range position = (the session's close - lowest low
   of the last 20 sessions) / (highest high of the last 20 sessions - lowest low
   of the last 20 sessions), including the decision session (highs and lows
   define the range). The name passes only if this value is strictly below 0.33.
5. Every name that passes both tests is held long for the next session in equal
   weight, 1/N of NAV for N qualifying names, so the book is 100% invested
   whenever at least one name qualifies (with one qualifier it takes the whole
   book).
6. Hold for one session only, from the open to the close: sell everything at that
   session's close (decision at close-1, filled at the close). A name that
   qualifies again at that close is bought again at the following open. When no
   name qualifies the book stays in cash.

Implementation notes
* Intraday mode with one bar per day and two decision times. "close-1" returns no
  positions, which fills at that session's close and sells what was bought at
  its open. "close" computes the signals, including the session just ended, and
  the target weights fill at the next session's open.
* A name is skipped if it lacks 20 valid high, low and close bars, if its highest
  high does not exceed its lowest low, or if its closes have zero variance.
* The opening price is not used by any signal, so it is not requested.
* Prices are the engine's adjusted bars, on one basis across the 20-bar window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20
MIN_R_SQUARED = 0.5
MAX_RANGE_POSITION = 0.33


def _qualifies(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> bool:
    """True if the last WINDOW bars pass both the trend and the channel test."""
    if not (np.isfinite(high).all() and np.isfinite(low).all() and np.isfinite(close).all()):
        return False
    top = float(high.max())
    bottom = float(low.min())
    if top <= bottom or float(close.max()) == float(close.min()):
        return False

    x = np.arange(WINDOW, dtype=float)
    dx = x - x.mean()
    dy = close - close.mean()
    sxx = float((dx * dx).sum())
    syy = float((dy * dy).sum())
    sxy = float((dx * dy).sum())
    slope = sxy / sxx
    r_squared = sxy ** 2 / (sxx * syy)
    if not (slope > 0.0 and r_squared > MIN_R_SQUARED):
        return False

    range_position = (float(close[-1]) - bottom) / (top - bottom)
    return range_position < MAX_RANGE_POSITION


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "IWM", "NVDA", "AAPL", "MSFT",
        "AMZN", "GOOGL", "META", "TSLA", "AVGO",
    ]
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "1Day"
    fields = ["high", "low", "close"]
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # At close-1 everything is sold at the close.
        if not ctx.is_close or len(prices) < WINDOW:
            return {}

        window = prices.iloc[-WINDOW:]
        selected = [
            t for t in self.universe
            if _qualifies(
                window["high"][t].to_numpy(dtype=float),
                window["low"][t].to_numpy(dtype=float),
                window["close"][t].to_numpy(dtype=float),
            )
        ]
        if not selected:
            return {}
        weight = 1.0 / len(selected)
        return {t: weight for t in selected}
