"""Gold futures 120-day mean-return trend (long/flat).

Paper: Nguyen, T. B., Nguyen, V. T. and Nguyen, A. T. (2026), "Do short-term
momentum profits survive realised bid-ask spreads? Evidence from the Vietnamese
physical gold market", Journal of Economic and Banking Studies 6(3), 17-26.
doi:10.59276/2734-9853/jebs.bav.1563

Rules (meta.json "rules"):
1. Instrument: GC=F only. Rebalance daily on each NYSE session.
2. On each decision date t, using closes up to and including t, compute the
   daily simple returns of GC=F over the last 120 sessions and take their
   arithmetic mean.
3. If the mean is strictly greater than 0, the target weight in GC=F is +1.0
   (100% of NAV notional). Otherwise the target weight is 0 (flat).
4. Never short. Cash earns nothing. Leverage is never above 1.0.
5. Do nothing until 120 sessions of history are available; stay flat until then.
6. Expected to be flat roughly a quarter to a third of the time, during gold
   downtrends and sideways declines.

Implementation notes
* 120 daily returns need 121 closes; with fewer valid closes the weight is 0.
* Rule 1 says to rebalance daily, so the target weight (1.0 or 0.0) is returned
  on every session, as the extraction notes ask. This resets the notional to
  100% of NAV each day while long (the simplest reading of "target weight").
* Prices are back-adjusted settlements, so returns are real contract returns.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GC=F"
WINDOW = 120
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["GC=F"]
    rebalance = "D"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna()
        if len(closes) < WINDOW + 1:
            return {TICKER: 0.0}
        returns = closes.iloc[-(WINDOW + 1):].pct_change().iloc[1:]
        mean_ret = float(returns.mean())
        if mean_ret == mean_ret and mean_ret > 0.0:
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
