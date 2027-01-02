"""Hourly moving-average slope trend on 10-year Treasuries (IEF).

Paper: Arnal, A. F. and Patrick, E. A. (2015), "Risks and Rewards of Trading
Futures", Digital WPI (Major Qualifying Project, Worcester Polytechnic
Institute). https://digitalcommons.wpi.edu/mqp-all/1423

Rules (meta.json "rules"):
1. Trade IEF on 60-minute bars built from regular-hours prices (09:30-16:00 US
   Eastern). The calculations run across day boundaries, so they include bars
   from earlier sessions.
2. At each decision time, compute the simple moving average of the closes of the
   last 10 completed hourly bars (simple average and 10-bar length are our
   choice). The slope is this average minus the same average as it stood one
   completed bar earlier (our choice of slope definition).
3. When the slope crosses above zero, go long; when it crosses below zero, go
   short (reversing any opposite position). While the slope keeps its sign or is
   exactly zero, make no change. At the first decision, take the side given by
   the current sign of the slope (our choice).
4. Decide at the end of each hourly bar: 10:30, 11:30, 12:30, 13:30, 14:30,
   15:30 and the close (our choice of clock times). Orders fill one minute
   later, so a signal at the close fills at the next day's open.
5. Position size is fixed at +100% of NAV when long and -100% of NAV when short
   (our choice, standing in for the paper's single contract). The strategy is
   always long or short once started.
6. Apply no stop-loss, profit target or other exit: a position is closed only by
   the opposite slope signal (our choice, because the paper does not report its
   exit levels or conditions).

Implementation notes
* SMA10(t) - SMA10(t-1) equals (close[t] - close[t-10]) / 10. It is computed in
  that form to avoid floating-point noise. It needs 11 completed bars; with
  fewer, nothing is done.
* A slope with absolute value below 1e-12 counts as exactly zero: no change.
* A "cross" is read from the position held: the target side is the sign of the
  slope, and an order is sent only when it differs from the side of
  ctx.holdings. This also covers the first decision and avoids rebalancing back
  to 100% every hour.
* If any of the 11 closes is missing, no change is made.
* On early-close days the engine skips the clock times after the close, and the
  last bar ends at the early close. Positions are held overnight.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "IEF"
SMA_BARS = 10
POSITION = 1.0
ZERO_SLOPE = 1e-12


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = ["10:30", "11:30", "12:30", "13:30", "14:30", "15:30", "close"]
    bar = "60Min"
    lookback = SMA_BARS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].to_numpy()[-(SMA_BARS + 1):]
        if len(closes) < SMA_BARS + 1 or not np.isfinite(closes).all():
            return None

        slope = float(closes[-1] - closes[0]) / SMA_BARS
        if abs(slope) < ZERO_SLOPE:
            return None

        target = POSITION if slope > 0.0 else -POSITION
        held = ctx.holdings.get(TICKER, 0.0)
        if held * target > 0.0:
            return None
        return {TICKER: target}
