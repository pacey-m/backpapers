"""Term-structure forecast of excess bond returns (forward-rate factor timing).

Paper: Wei, M. and Wright, J. H. (2011), "Reverse Regressions and Long-Horizon
Forecasting", Journal of Applied Econometrics. doi:10.1002/jae.1274

Rules (meta.json "rules"):
1. Decide at the last session of each month. Read the closing levels of ^IRX
   (3-month yield), ^FVX (5-year yield) and ^TNX (10-year yield), each in percent.
2. Compute the forward-rate factor
   f = (^TNX - ^IRX) + 0.5*((^FVX - ^IRX) - (^TNX - ^FVX)). This is the slope
   plus a curvature adjustment that proxies the tent-shaped forward-rate
   combination.
3. Compute f at every session-end available in the last 500 sessions of
   history. Take the median of those values, M.
4. If today's f is greater than M, set the IEF weight to +1.0. Otherwise set it
   to -0.5. The expected time short is roughly half.
5. All other weights are 0 (signal tickers are never traded). Uninvested cash
   earns nothing.

Implementation notes
* The extraction notes say "month-end closes", but rule 3 asks for f at every
  session-end in the last 500 sessions; the rules win. f is computed on daily
  closes, and "today's f" is the decision date's close, which on a monthly
  decision is the month-end close.
* The 500-session window includes the decision date. Rows where any yield is
  NaN are dropped before computing the factor.
* Data guard from the extraction notes: if fewer than 250 valid factor values
  are available, or today's f is missing, hold no position (IEF weight 0). With
  complete data and lookback = 500 this never fires.
* The engine's forced first decision is not a month-end; the latest close
  stands in for the month-end close there.
* The ^ tickers always get weight 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
MIN_OBS = 250
CURVATURE_WEIGHT = 0.5
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["IEF", "^TNX", "^FVX", "^IRX"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {"IEF": 0.0, "^TNX": 0.0, "^FVX": 0.0, "^IRX": 0.0}

        window = prices.iloc[-WINDOW:]
        yields = window[["^TNX", "^FVX", "^IRX"]]
        last_valid = bool(yields.iloc[-1].notna().all())
        yields = yields.dropna()
        if not last_valid or len(yields) < MIN_OBS:
            return out

        tnx, fvx, irx = yields["^TNX"], yields["^FVX"], yields["^IRX"]
        f = (tnx - irx) + CURVATURE_WEIGHT * ((fvx - irx) - (tnx - fvx))

        today = float(f.iloc[-1])
        median = float(f.median())
        out["IEF"] = LONG_WEIGHT if today > median else SHORT_WEIGHT
        return out
