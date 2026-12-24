"""January optimism: high-uncertainty stocks long in January, short the rest of the year.

Paper: Ciccone, S. J. (2011), "Investor Optimism, False Hopes and the January
Effect", Journal of Behavioral Finance 12(3). doi:10.1080/15427560.2011.602197

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. Decisions are made at
   each month-end session.
2. Uncertainty proxy (forecast dispersion is not available): the standard
   deviation of daily simple returns over the last 126 sessions. A stock needs
   at least 120 valid returns to be ranked.
3. Rank all eligible stocks by this volatility. The high group is the top
   quintile and the low group is the bottom quintile.
4. Regime: if the decision date falls in December, the target month is January.
   In that case go long the high group and short the low group, each leg
   equal-weighted, with +100% total on the long leg and -100% total on the
   short leg.
5. For decisions made at the end of any month from January through November,
   the target month is February to December. In that case reverse the sides:
   short the high group (-100% total) and long the low group (+100% total).
6. Gross exposure is 2.0 and net exposure is about 0. There is no leverage
   beyond this and no cash interest.
7. Rebalance fully at every month-end to the new target weights.

Implementation notes
* Returns are close-to-close simple returns of the adjusted closes; the window
  is the last 126 returns (127 price rows). Missing or non-finite returns do not
  count as valid; stocks with fewer than 120 valid returns are dropped.
* Volatility is the sample standard deviation (ddof=1) of the valid returns.
* Quintile size n = floor(eligible / 5); each long name gets +1/n and each short
  name -1/n. Ties in volatility are broken by ticker (alphabetical) via a stable
  sort.
* The regime is read from the decision date's calendar month (month 12 ->
  January regime). The engine's forced first decision in late December 2017
  therefore uses the January regime, consistent with rule 4.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 126
MIN_VALID = 120
QUANTILE = 5
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices.where(prices > 0)
        rets = (px / px.shift(1) - 1.0).iloc[-VOL_WINDOW:]
        rets = rets.replace([np.inf, -np.inf], np.nan)

        valid = rets.count()
        vol = rets.std(ddof=1)
        vol = vol[(valid >= MIN_VALID) & np.isfinite(vol)]

        n = len(vol) // QUANTILE
        if n == 0:
            return {}

        ranked = vol.sort_index().sort_values(kind="mergesort")
        low = list(ranked.index[:n])
        high = list(ranked.index[-n:])

        if ctx.date.month == 12:
            long_leg, short_leg = high, low
        else:
            long_leg, short_leg = low, high

        w = LEG_GROSS / n
        out: dict[str, float] = {str(t): float(w) for t in long_leg}
        for t in short_leg:
            out[str(t)] = float(-w)
        return out
