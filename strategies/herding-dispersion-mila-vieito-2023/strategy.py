"""MILA herding-state basket continuation.

Paper: Vieito, J. P., Espinosa-Mendez, C., Wong, W.-K., Batmunkh, M.-U.,
Choijil, E. and Abd-Allah, M. H. (2023), "Herding behavior in integrated
financial markets: the case of MILA", International Journal of Emerging
Markets. doi:10.1108/ijoem-08-2021-1202

Rules (meta.json "rules"):
1. Each day, compute for each of the three ETFs the daily simple return, using
   adjusted closes.
2. Compute the daily cross-sectional absolute deviation (CSAD) as the mean over
   the three ETFs of |r_i - r_mkt|, where r_mkt is the equal-weight mean return
   of the three.
3. Compute CSAD20, the 20-session average of CSAD, and the median of CSAD20
   over the previous 250 sessions (excluding today's value).
4. Herding state: CSAD20 is below that 250-session median.
5. Direction: the sign of the equal-weight basket's cumulative return over the
   last 10 sessions.
6. In a herding state, set each ETF's weight to (1/3) * direction (long all
   three when direction is positive, short all three when negative). Gross
   exposure is 1.
7. Outside a herding state, or when the direction is exactly zero, hold all
   weights at 0 (cash).
8. Recompute daily. Expected to be in the market roughly half the time.

Implementation notes
* The basket's 10-session cumulative return compounds the last 10 daily
  equal-weight mean returns r_mkt: prod(1 + r_mkt) - 1 (simplest reading of
  "equal-weight basket").
* The median uses the 250 CSAD20 values before today's. Until 251 CSAD20 values
  exist (271 price rows), there is no signal and the strategy holds cash.
* Weights are re-sent every session, so drifted positions are reset to 1/3 each.
* lookback = 300 sessions covers the 271 rows needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CSAD_WINDOW = 20
MEDIAN_WINDOW = 250
DIRECTION_WINDOW = 10
LEG = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["ECH", "EPU", "EWW"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        rets = prices[self.universe].pct_change().iloc[1:]
        r_mkt = rets.mean(axis=1)
        csad = rets.sub(r_mkt, axis=0).abs().mean(axis=1)
        csad20 = csad.rolling(CSAD_WINDOW).mean().dropna()
        if len(csad20) < MEDIAN_WINDOW + 1 or len(r_mkt) < DIRECTION_WINDOW:
            return flat

        today = float(csad20.iloc[-1])
        median = float(csad20.iloc[-(MEDIAN_WINDOW + 1):-1].median())
        if not (np.isfinite(today) and np.isfinite(median)) or not today < median:
            return flat

        cum = float((1.0 + r_mkt.iloc[-DIRECTION_WINDOW:]).prod() - 1.0)
        if not np.isfinite(cum) or cum == 0.0:
            return flat
        direction = 1.0 if cum > 0.0 else -1.0
        return {t: float(LEG * direction) for t in self.universe}
