"""Forward-rate factor timing of Treasury bonds.

Paper: Cochrane, J. H. and Piazzesi, M. (2005), "Bond Risk Premia",
American Economic Review 95(1), 138-160. doi:10.1257/0002828053828581

Rules (meta.json "rules"):
1. Signal inputs, daily closes in percent: s = ^IRX (3-month yield), m = ^FVX
   (5-year yield), t = ^TNX (10-year yield). Forward-fill missing values and use
   only dates on which all three are available after filling.
2. For every day, compute the forward rate from 3 months to 5 years,
   f_mid = (5 * m - 0.25 * s) / 4.75, and the forward rate from 5 to 10 years,
   f_long = (10 * t - 5 * m) / 5.
3. The daily tent factor is x = f_mid - 0.5 * (s + f_long): a positive weight on
   the middle forward rate and negative weights on both ends.
4. Smooth the factor with a simple average of the last 21 sessions of x, giving X.
5. At each month-end, compare the current X with the mean of the daily X values
   over the last 504 sessions (including today). If fewer than 504 values of X
   are available, use all of them, provided there are at least 250; otherwise
   hold nothing.
6. If the current X is above that mean, set the weights to SHY +1.0 and IEI +1.0
   (gross exposure 2).
7. If the current X is below that mean, set the weights to SHY -1.0 and IEI -1.0.
   If it is exactly equal, hold nothing.
8. The yield indices always have weight 0. Positions are held until the next
   month-end decision. The position is expected to be short a large part of the
   time, roughly half.

Implementation notes
* "Sessions" in rules 4 and 5 are the rows left after rule 1 (forward-fill, then
  drop dates without all three yields).
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; the same comparison is applied to the data up to that date.
* lookback = 700 sessions covers the 504 values of X plus the 20 extra rows the
  21-session average needs.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_YIELD = "^IRX"
MID_YIELD = "^FVX"
LONG_YIELD = "^TNX"
BONDS = ["SHY", "IEI"]
SMOOTH_SESSIONS = 21
MEAN_SESSIONS = 504
MIN_VALUES = 250
BOND_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SHY", "IEI", "^IRX", "^FVX", "^TNX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        yields = prices[[SHORT_YIELD, MID_YIELD, LONG_YIELD]].ffill().dropna()
        s = yields[SHORT_YIELD]
        m = yields[MID_YIELD]
        t = yields[LONG_YIELD]

        f_mid = (5.0 * m - 0.25 * s) / 4.75
        f_long = (10.0 * t - 5.0 * m) / 5.0
        x = f_mid - 0.5 * (s + f_long)

        smoothed = x.rolling(SMOOTH_SESSIONS).mean().dropna()
        if len(smoothed) < MIN_VALUES:
            return flat

        current = float(smoothed.iloc[-1])
        average = float(smoothed.iloc[-MEAN_SESSIONS:].mean())

        if current > average:
            side = BOND_WEIGHT
        elif current < average:
            side = -BOND_WEIGHT
        else:
            return flat

        return {**flat, **{ticker: side for ticker in BONDS}}
