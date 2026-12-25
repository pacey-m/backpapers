"""Stock market timing with the bond forward-rate factor.

Paper: Cochrane, J. H. and Piazzesi, M. (2005), "Bond Risk Premia",
American Economic Review 95(1), 138-160. doi:10.1257/0002828053828581

Rules (meta.json "rules"):
1. Rebalance on the last NYSE session of each month. SPY is the only traded
   instrument; ^IRX, ^FVX and ^TNX are signals only and always have weight 0.
2. For each month-end, take the last available close on or before that date of
   ^IRX (yield at maturity 0.25 years), ^FVX (5 years) and ^TNX (10 years), all
   in percent, used as quoted and treated as zero-coupon yields.
3. Fit the quadratic curve y(m) = c0 + c1*m + c2*m^2 exactly through the three
   points (0.25, ^IRX), (5, ^FVX), (10, ^TNX).
4. Compute y(n) from this curve for n = 1, 2, 3, 4, 5 years. Set f1 = y(1), and
   for n = 2..5 set the one-year forward rate f_n = n*y(n) - (n-1)*y(n-1).
5. Compute the raw factor
   x = -2.14*f1 + 0.81*f2 + 3.00*f3 + 0.80*f4 - 2.08*f5
   (the intercept is left out because it does not affect the comparison below).
6. The smoothed factor for a month-end is the simple average of x at that
   month-end and the two previous month-ends.
7. Compute the mean of the last 24 monthly values of the smoothed factor,
   including the current one (this needs 26 month-end observations of x).
8. If the current smoothed factor is above that 24-month mean, set SPY to +1.0
   (100% of NAV long). If it is below, set SPY to -1.0 (100% of NAV short). If
   the two are equal, or there is not enough history, set SPY to 0.
9. The position is held until the next month-end. The rule is not long-only.

Implementation notes
* Yields are forward-filled before taking the last row of each calendar month,
  which gives the last available close on or before each month-end (rule 2). A
  month has no x only if a yield has no earlier value in the window at all.
* The decision date is the current month-end. (The engine's one forced initial
  decision is not a month-end; there the latest close stands in for it.)
* "Not enough history" means fewer than 26 monthly rows, or any missing yield
  among the last 26.
* lookback = 600 sessions always spans at least 26 calendar months.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
SIGNALS = ["^IRX", "^FVX", "^TNX"]
SIGNAL_MATURITIES = [0.25, 5.0, 10.0]
CURVE_MATURITIES = [1.0, 2.0, 3.0, 4.0, 5.0]
FACTOR_WEIGHTS = [-2.14, 0.81, 3.00, 0.80, -2.08]
SMOOTH_MONTHS = 3
MEAN_MONTHS = 24
MONTHS_NEEDED = MEAN_MONTHS + SMOOTH_MONTHS - 1


def raw_factor(yields: np.ndarray) -> np.ndarray:
    """Factor x for each row of ``yields`` (columns in SIGNALS order)."""
    fit = np.array([[1.0, m, m ** 2] for m in SIGNAL_MATURITIES])
    coefs = np.linalg.solve(fit, yields.T)
    curve = np.array([[1.0, n, n ** 2] for n in CURVE_MATURITIES])
    zero = curve @ coefs
    scaled = np.array(CURVE_MATURITIES)[:, None] * zero
    # f1 = 1*y(1); f_n = n*y(n) - (n-1)*y(n-1)
    forwards = np.diff(scaled, axis=0, prepend=0.0)
    return np.array(FACTOR_WEIGHTS) @ forwards


class Strategy(BaseStrategy):
    universe = ["SPY", "^IRX", "^FVX", "^TNX"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices[SIGNALS].ffill()
        month_end = filled.groupby(filled.index.to_period("M")).last()
        recent = month_end.iloc[-MONTHS_NEEDED:]
        if len(recent) < MONTHS_NEEDED or bool(recent.isna().any().any()):
            return {TRADED: 0.0}

        factor = pd.Series(raw_factor(recent.to_numpy(dtype=float)), index=recent.index)
        smoothed = factor.rolling(SMOOTH_MONTHS).mean().iloc[-MEAN_MONTHS:]
        current = float(smoothed.iloc[-1])
        average = float(smoothed.mean())

        if current > average:
            return {TRADED: 1.0}
        if current < average:
            return {TRADED: -1.0}
        return {TRADED: 0.0}
