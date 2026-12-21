"""Credit excess-return momentum spillover to equities (CDS momentum proxy).

Paper: Lee, J., Naranjo, A. and Sirmans, S. (2021), "CDS Momentum: Slow-Moving
Credit Ratings and Cross-Market Spillovers", The Review of Asset Pricing
Studies. doi:10.1093/rapstu/raaa025

Rules (meta.json "rules"):
1. At each month-end, compute the credit excess return as the 63-session total
   return of HYG minus the 63-session total return of IEF, using adjusted closes.
2. If the credit excess return is greater than 0, set the SPY weight to +1.0.
3. If the credit excess return is less than or equal to 0, set the SPY weight
   to -1.0.
4. HYG and IEF always have weight 0; there are no other positions. Execution
   follows the engine convention, at the next session's close.
5. The strategy is expected to be short roughly 30-40% of the time.

Implementation notes
* The 63-session total return is close[t] / close[t-63] - 1 on adjusted closes,
  so it needs 64 rows; lookback = 70 leaves a small margin.
* Rule 5 is a descriptive expectation, not a trading rule, so it is not coded.
* The engine's forced first decision is not a month-end; there the latest close
  stands in for the month-end close, as everywhere else.
* The engine never passes missing prices; if the signal were nonetheless not
  finite, the comparison "> 0" is false and rule 3 applies (SPY -1.0).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 63
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "HYG", "IEF"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        base = prices.iloc[-(WINDOW + 1)]
        hyg_ret = float(last["HYG"] / base["HYG"] - 1.0)
        ief_ret = float(last["IEF"] / base["IEF"] - 1.0)
        excess = hyg_ret - ief_ret
        spy = LONG_WEIGHT if excess > 0.0 else SHORT_WEIGHT
        return {"SPY": spy, "HYG": 0.0, "IEF": 0.0}
