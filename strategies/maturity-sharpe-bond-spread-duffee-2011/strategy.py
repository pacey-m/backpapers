"""Short-maturity minus long-maturity Treasury futures spread (vol-balanced).

Paper: Duffee, G. R. (2011), "Sharpe ratios in term structure models",
working paper, Johns Hopkins University.
http://www.econ2.jhu.edu/REPEC/papers/wp575.pdf

Rules (meta.json "rules"):
1. Universe: ZT=F (long leg) and ZB=F (short leg).
2. At each month-end, estimate each future's daily return volatility from the
   last 60 sessions.
3. Set raw weights +1/vol_ZT for ZT and -1/vol_ZB for ZB.
4. Scale both weights by one common factor so that gross exposure (sum of
   absolute weights) equals 1.5. If the volatilities are unavailable, hold no
   position.
5. Hold until the next month-end, then recompute. The position is always on;
   there is no timing filter.
6. Because of the volatility balancing, ZT is expected to carry a much larger
   notional weight than ZB.

Implementation notes
* Volatility is the sample standard deviation of the last 60 simple daily
  returns of the back-adjusted continuous series (61 prices). Returns of the
  back-adjusted series are real returns of the contract held, so no roll jump
  enters the estimate. Annualising is unnecessary: the common scale factor
  cancels it.
* Weights: w_ZT = +1.5 * (1/vol_ZT) / (1/vol_ZT + 1/vol_ZB),
           w_ZB = -1.5 * (1/vol_ZB) / (1/vol_ZT + 1/vol_ZB).
* "Volatilities unavailable" is read as: fewer than 60 valid returns for
  either leg, or a non-finite or non-positive volatility. Then both weights
  are 0 (flat).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest 60 sessions.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = "ZT=F"
SHORT_LEG = "ZB=F"
VOL_WINDOW = 60
GROSS = 1.5


class Strategy(BaseStrategy):
    universe = ["ZT=F", "ZB=F"]
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {LONG_LEG: 0.0, SHORT_LEG: 0.0}
        rets = prices[[LONG_LEG, SHORT_LEG]].pct_change().iloc[-VOL_WINDOW:]
        if len(rets) < VOL_WINDOW or rets.isna().any().any():
            return flat
        vol_zt = float(rets[LONG_LEG].std())
        vol_zb = float(rets[SHORT_LEG].std())
        for v in (vol_zt, vol_zb):
            if not math.isfinite(v) or v <= 0.0:
                return flat
        inv_zt = 1.0 / vol_zt
        inv_zb = 1.0 / vol_zb
        total = inv_zt + inv_zb
        return {
            LONG_LEG: float(GROSS * inv_zt / total),
            SHORT_LEG: float(-GROSS * inv_zb / total),
        }
