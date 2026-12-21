"""S&P 500 with a trend-based currency hedge for a non-USD (euro-based) investor.

Paper: Soberon, G. (2026), "Protecting an S&P 500 Investment in the Currency You
Spend: Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31
Currencies", Zenodo working paper. doi:10.5281/zenodo.25406056

Rules (meta.json "rules"):
1. Each week (last session of the week), compute the 200-session simple moving
   average of the back-adjusted 6E=F price series, and compare it with the
   latest 6E=F close.
2. ES=F weight is always +1.0.
3. If the 6E=F close is above its 200-session average (dollar weakening against
   the euro), set the 6E=F weight to +1.0, which hedges the dollar exposure of a
   euro-based investor. Otherwise set the 6E=F weight to 0.
4. Gross exposure is therefore at most 2.0. No cash interest is assumed.
5. Expect the hedge to be on roughly half the time.

Implementation notes
* The SMA is the mean of the last 200 back-adjusted 6E=F settlement prices,
  including the decision date's close. Back-adjustment scales earlier levels, so
  comparing the latest price with its own moving average is valid.
* At every weekly decision both weights are set in full (ES=F back to +1.0
  notional, 6E=F to +1.0 or 0), as the rules state the target weights.
* If fewer than 200 valid 6E=F prices are available (should not happen given the
  lookback), the hedge is off.
* The engine's forced first decision may not be a week-end; the rule is applied
  the same way there.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_SESSIONS = 200
EQUITY = "ES=F"
HEDGE = "6E=F"
EQUITY_WEIGHT = 1.0
HEDGE_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "6E=F"]
    rebalance = "W"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        fx = prices[HEDGE].dropna()
        hedge = 0.0
        if len(fx) >= SMA_SESSIONS:
            sma = float(fx.iloc[-SMA_SESSIONS:].mean())
            close = float(fx.iloc[-1])
            if close > sma:
                hedge = HEDGE_WEIGHT
        return {EQUITY: EQUITY_WEIGHT, HEDGE: hedge}
