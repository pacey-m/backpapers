"""Yield-curve slope duration timing (US Treasuries).

Paper: Dec, M. (2026), "Can the yield curve be read at face value? Expectations
hypothesis tests in Poland, the US and the euro area", International Review of
Economics & Finance. doi:10.1016/j.iref.2026.106055

Rules (meta.json "rules"):
1. At each month-end (last session of the month), compute the term spread as
   the ^TNX close minus the ^IRX close. Both are yields in percent.
2. Compute the trailing average of the daily term spread over the last 500
   sessions, including the current one.
3. If today's term spread is strictly above that average, the curve is steep:
   target 100% IEF and 0% SHY.
4. Otherwise target 0% IEF and 100% SHY.
5. ^TNX and ^IRX are signals only and always have weight 0. The portfolio is
   always fully invested in one of the two ETFs, with no shorting and no
   leverage.

Implementation notes
* Following the extraction step's notes: missing ^TNX / ^IRX values are
  forward-filled (the engine normally passes no gaps, so this is a safeguard).
  If fewer than 500 valid spread observations exist, the average uses all valid
  ones, with a minimum of 250; below that minimum, or if today's spread is
  missing, the portfolio holds 100% SHY.
* The engine's one forced initial decision (two sessions before the start of
  reporting) is not a month-end; there the latest close stands in for the
  month-end close.
* ^TNX and ^IRX are always returned with weight 0.0.
* lookback = 500 sessions, exactly the averaging window.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG = "IEF"
SHORT = "SHY"
TEN_YEAR = "^TNX"
THREE_MONTH = "^IRX"
WINDOW = 500
MIN_OBS = 250


class Strategy(BaseStrategy):
    universe = ["IEF", "SHY", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        yields = prices[[TEN_YEAR, THREE_MONTH]].ffill()
        spread = yields[TEN_YEAR] - yields[THREE_MONTH]
        today = spread.iloc[-1]
        valid = spread.dropna().iloc[-WINDOW:]

        steep = False
        if pd.notna(today) and len(valid) >= MIN_OBS:
            steep = float(today) > float(valid.mean())

        return {
            LONG: 1.0 if steep else 0.0,
            SHORT: 0.0 if steep else 1.0,
            TEN_YEAR: 0.0,
            THREE_MONTH: 0.0,
        }
