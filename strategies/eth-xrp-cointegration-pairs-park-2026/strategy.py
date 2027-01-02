"""Ether-XRP cointegration pairs trading.

Paper: Park, T. (2026), "Statistical Arbitrage Strategies Using Cointegration
Analysis in Cryptocurrency Markets", International Journal of Science and
Research Archive 18(02), 516-529. doi:10.30574/ijsra.2026.18.2.0283

Rules (meta.json "rules"):
1. Use daily closes of ETH-USD and XRP-USD. Evaluate the rule at every daily
   close, and trade the pair regardless of any cointegration test result.
2. On each decision date, estimate the hedge coefficient beta by ordinary least
   squares of ln(ETH) on ln(XRP), with an intercept, over the trailing 365 daily
   closes including today (window length and daily re-estimation are our
   choice). Stay in cash until 365 joint observations exist.
3. Form the spread S = ln(ETH) - beta * ln(XRP) for the last 60 days, applying
   today's beta to all 60 days (our choice).
4. Compute the z-score as today's spread minus the 60-day mean of the spread,
   divided by its 60-day sample standard deviation. Both statistics include
   today.
5. When flat, open a long spread position (long ETH, short XRP) if z < -2.0, and
   a short spread position (short ETH, long XRP) if z > +2.0. Do not open when
   |z| > 3.0, the stop level (our choice).
6. Close a long spread position when z reaches or exceeds 0, and a short spread
   position when z reaches or falls below 0. If the opposite entry condition
   already holds at that same close, reverse the position (our choice).
7. Stop out: close a long spread position if z < -3.0, and a short spread
   position if z > +3.0. A new trade may be opened on any later day on which an
   entry condition holds again, with no waiting period (our choice).
8. Size each trade with equal dollar legs of 10% of NAV long and 10% of NAV
   short, so that the whole pair position is 20% of NAV (reading the 20% cap as
   applying to the pair is our choice). Make no rebalancing trades while a
   position is open, and hold the rest in cash.

Implementation notes
* Joint observations are rows on which both coins have a positive close. With
  fewer than 365 of them in the window, nothing is traded.
* The regression intercept drops out of the z-score, because the 60-day mean of
  the spread is subtracted. A small or negative beta is used as it is; the legs
  stay equal in dollars.
* The direction of the open position is the sign of the ETH holding.
* An entry needs 2 < |z| <= 3. The stop applies on the adverse side only; a jump
  past zero is a mean exit, reversed on the same close only if 2 < |z| <= 3.
* Exits and stops are checked on daily closes only.
* None ("no change") is returned while a position is open with no exit, while
  flat with no entry, and when beta or the z-score cannot be computed (zero or
  non-finite variance).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETH = "ETH-USD"
XRP = "XRP-USD"
BETA_WINDOW = 365
Z_WINDOW = 60
ENTRY_Z = 2.0
STOP_Z = 3.0
LEG = 0.10

LONG_SPREAD = {ETH: LEG, XRP: -LEG}
SHORT_SPREAD = {ETH: -LEG, XRP: LEG}
FLAT = {ETH: 0.0, XRP: 0.0}


class Strategy(BaseStrategy):
    universe = [ETH, XRP]
    rebalance = "D"
    lookback = BETA_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        z = self._z_score(prices)
        if z is None:
            return None

        # Entry signal at this close: +1 long spread, -1 short spread, 0 none.
        signal = 0
        if ENTRY_Z < abs(z) <= STOP_Z:
            signal = -1 if z > 0.0 else 1

        held = ctx.holdings.get(ETH, 0.0)
        if held > 0.0:
            if z >= 0.0:  # mean exit, possibly reversing
                return dict(SHORT_SPREAD) if signal < 0 else dict(FLAT)
            if z < -STOP_Z:  # stop
                return dict(FLAT)
            return None
        if held < 0.0:
            if z <= 0.0:  # mean exit, possibly reversing
                return dict(LONG_SPREAD) if signal > 0 else dict(FLAT)
            if z > STOP_Z:  # stop
                return dict(FLAT)
            return None

        if signal > 0:
            return dict(LONG_SPREAD)
        if signal < 0:
            return dict(SHORT_SPREAD)
        return None

    def _z_score(self, prices: pd.DataFrame) -> float | None:
        """Today's z-score of the spread, or None if it cannot be computed."""
        closes = prices[[ETH, XRP]]
        joint = closes.where(closes > 0.0).dropna()
        if len(joint) < BETA_WINDOW:
            return None
        window = joint.iloc[-BETA_WINDOW:]
        y = np.log(window[ETH].to_numpy(dtype=float))
        x = np.log(window[XRP].to_numpy(dtype=float))

        dx = x - x.mean()
        sxx = float(np.dot(dx, dx))
        if not sxx > 0.0:
            return None
        beta = float(np.dot(dx, y - y.mean())) / sxx

        spread = y[-Z_WINDOW:] - beta * x[-Z_WINDOW:]
        std = float(spread.std(ddof=1))
        if not (math_is_positive := np.isfinite(std) and std > 0.0):
            return None
        z = float((spread[-1] - spread.mean()) / std)
        return z if np.isfinite(z) else None
