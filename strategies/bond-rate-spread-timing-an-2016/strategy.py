"""Treasury bond timing from the short rate and term spread.

Paper: An, B.-J. (2016), "Three Essays on Asset Pricing", Columbia Academic
Commons (Columbia University). doi:10.7916/d8c82nv1

Rules (meta.json "rules"):
1. The decision is made at the last session of each month, using the latest
   available closes on or before that date of the yield indices ^IRX (13-week
   bill), ^FVX (5-year) and ^TNX (10-year). Each is quoted in percent and is
   divided by 100 to give a decimal annual rate.
2. Short rate r = ^IRX / 100.
3. The 2-year yield is approximated by linear interpolation in maturity between
   the 13-week and 5-year yields: y2 = r + (1.75 / 4.75) * (y5 - r), where
   y5 = ^FVX / 100.
4. Term spread s = y10 - y2, where y10 = ^TNX / 100.
5. Forecast of next month's bond return above cash:
   f = -0.0020 + 0.0340 * r + 0.2653 * s. The three coefficients are fixed at
   the paper's estimates and are never re-estimated.
6. If f > 0, hold IEF at a weight of +1.0. If f < 0, hold IEF at a weight of
   -1.0 (short). If f is exactly 0, hold nothing.
7. The weights of ^IRX, ^FVX and ^TNX are always 0. No stocks are held, and
   positions are reset to these weights at each month-end.

Implementation notes
* Missing yield values are forward-filled within the window up to the decision
  date. If any of the three yields still has no value, all weights are zero.
* Very low or negative ^IRX values are used as they are.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied there to the latest closes.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

BOND = "IEF"
SHORT_YIELD = "^IRX"
FIVE_YEAR_YIELD = "^FVX"
TEN_YEAR_YIELD = "^TNX"
YIELDS = [SHORT_YIELD, FIVE_YEAR_YIELD, TEN_YEAR_YIELD]

INTERCEPT = -0.0020
SHORT_RATE_COEF = 0.0340
SPREAD_COEF = 0.2653
# Position of the 2-year maturity between 13 weeks (0.25 years) and 5 years.
TWO_YEAR_FRACTION = 1.75 / 4.75
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["IEF", "^IRX", "^FVX", "^TNX"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        latest = prices[YIELDS].ffill().iloc[-1]
        if latest.isna().any():
            return target

        short_rate = float(latest[SHORT_YIELD]) / 100.0
        five_year = float(latest[FIVE_YEAR_YIELD]) / 100.0
        ten_year = float(latest[TEN_YEAR_YIELD]) / 100.0

        two_year = short_rate + TWO_YEAR_FRACTION * (five_year - short_rate)
        spread = ten_year - two_year
        forecast = INTERCEPT + SHORT_RATE_COEF * short_rate + SPREAD_COEF * spread

        if forecast > 0.0:
            target[BOND] = POSITION
        elif forecast < 0.0:
            target[BOND] = -POSITION
        return target
