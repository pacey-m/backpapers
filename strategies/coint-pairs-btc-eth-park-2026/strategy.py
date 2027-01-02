"""Bitcoin-Ether cointegration pairs trading.

Paper: Park, T. (2026), "Statistical Arbitrage Strategies Using Cointegration
Analysis in Cryptocurrency Markets", International Journal of Science and
Research Archive 18(02), 516-529. doi:10.30574/ijsra.2026.18.2.0283

Rules (meta.json "rules"):
1. Trade only the BTC-USD and ETH-USD pair, deciding once a day on the daily
   close. BTC is the first leg and ETH the second.
2. On each day t, regress ln(BTC close) on ln(ETH close) by ordinary least
   squares with an intercept, using every day up to and including t on which
   both closes exist, and take the slope as the hedge ratio beta (expanding
   window, re-estimated daily, our choice). Hold no position until at least 365
   such days are available (our choice).
3. Build the spread S = ln(BTC) - beta * ln(ETH) for the last 60 days including
   t, using the beta estimated on day t for all 60 values (our choice).
4. Compute z = (S on day t minus the mean of those 60 spread values) divided by
   their standard deviation (sample standard deviation, our choice).
5. When flat, open a long spread if z < -2.0 and open a short spread if
   z > +2.0. Do not open when |z| > 3.0, where the stop would already apply
   (our choice). A new entry is allowed on any later day that meets these
   conditions, including after a stop (our choice).
6. Close a long spread when z has risen to 0 or above, and close a short spread
   when z has fallen to 0 or below.
7. Stop-loss: close an open position when |z| > 3.0 on the daily close (a long
   spread when z < -3.0, a short spread when z > +3.0).
8. A long spread is +10% of NAV in BTC and -10% in ETH; a short spread is -10%
   in BTC and +10% in ETH (equal dollar legs, 20% total gross exposure; reading
   the paper's 20% limit as covering both legs is our choice). Otherwise both
   weights are zero. Between entry and exit signals the position is left
   unchanged, and the rest of the capital stays in cash.

Implementation notes
* expanding = True: ``prices`` holds every day since both coins are priced, and
  lookback = 365 is the least the first decision needs.
* The current state is the sign of the BTC position in ``ctx.holdings``
  (positive = long spread, negative = short spread).
* Exit and stop are checked first, then the entry test. So a position closed
  because z jumped past the opposite entry bound (2 < |z| <= 3) is reversed on
  the same day. After a stop |z| > 3, so nothing is opened that day.
* The stop is checked on daily closes only (a close-based stop).
* If the 60-day standard deviation is zero or not finite (or beta cannot be
  estimated), nothing is changed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FIRST_LEG = "BTC-USD"
SECOND_LEG = "ETH-USD"
MIN_DAYS = 365
Z_WINDOW = 60
ENTRY_Z = 2.0
EXIT_Z = 0.0
STOP_Z = 3.0
LEG_WEIGHT = 0.10


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = MIN_DAYS
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        both = prices[[FIRST_LEG, SECOND_LEG]].dropna()
        if len(both) < MIN_DAYS:
            return {FIRST_LEG: 0.0, SECOND_LEG: 0.0}

        z = self._z_score(both)
        if z is None:
            return None

        held = ctx.holdings.get(FIRST_LEG, 0.0)
        if held > 0.0 and not (z >= EXIT_Z or z < -STOP_Z):
            return None
        if held < 0.0 and not (z <= EXIT_Z or z > STOP_Z):
            return None

        # Flat, or the open position is being closed today: test for an entry.
        if -STOP_Z <= z < -ENTRY_Z:
            return {FIRST_LEG: LEG_WEIGHT, SECOND_LEG: -LEG_WEIGHT}
        if ENTRY_Z < z <= STOP_Z:
            return {FIRST_LEG: -LEG_WEIGHT, SECOND_LEG: LEG_WEIGHT}
        if held != 0.0:
            return {FIRST_LEG: 0.0, SECOND_LEG: 0.0}
        return None

    def _z_score(self, both: pd.DataFrame) -> float | None:
        """z of today's spread against the last 60 days, with today's beta."""
        y = np.log(both[FIRST_LEG].to_numpy(dtype=float))
        x = np.log(both[SECOND_LEG].to_numpy(dtype=float))
        x_dev = x - x.mean()
        sxx = float(np.dot(x_dev, x_dev))
        if not sxx > 0.0:
            return None
        beta = float(np.dot(x_dev, y - y.mean())) / sxx

        spread = y[-Z_WINDOW:] - beta * x[-Z_WINDOW:]
        std = float(spread.std(ddof=1))
        if not math.isfinite(std) or std <= 0.0:
            return None
        z = float((spread[-1] - spread.mean()) / std)
        return z if math.isfinite(z) else None
