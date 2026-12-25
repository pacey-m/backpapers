"""Value minus glamour with pure style ETFs.

Paper: Lakonishok, J., Shleifer, A. and Vishny, R. W. (1994), "Contrarian
Investment, Extrapolation, and Risk", The Journal of Finance 49(5), 1541-1578.
doi:10.1111/j.1540-6261.1994.tb04772.x

Rules (meta.json "rules"):
1. Long leg: RPV (large-cap pure value), RFV (mid-cap pure value) and RZV
   (small-cap pure value). Short leg: RPG (large-cap pure growth), RFG (mid-cap
   pure growth) and RZG (small-cap pure growth).
2. At each month-end, set the weight of each of RPV, RFV and RZV to +1/3 of NAV.
3. At each month-end, set the weight of each of RPG, RFG and RZG to -1/3 of NAV.
4. The portfolio is therefore 100% long and 100% short (gross exposure 2, net
   0). There is no timing signal; weights are reset to these targets every month.
5. If a ticker has no price on the decision date, leave it and its same-size
   counterpart at zero weight and keep the other size pairs at +1/3 and -1/3.

Implementation notes
* The targets are returned on every call, including the engine's forced initial
  decision, which is not a month-end.
* "No price on the decision date" means the ticker's value in the last row of
  ``prices`` is missing. Both tickers of that size pair then get weight 0.
* Six weights of magnitude 1/3 sum to just under 2 in floating point, so gross
  exposure stays within the limit.
* Only the decision date's row is used; lookback is a small margin.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# (value ETF held long, growth ETF held short) for large, mid and small caps
SIZE_PAIRS = (("RPV", "RPG"), ("RFV", "RFG"), ("RZV", "RZG"))
LEG_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["RPV", "RFV", "RZV", "RPG", "RFG", "RZG"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        targets = {t: 0.0 for t in self.universe}
        for value, growth in SIZE_PAIRS:
            if pd.notna(close[value]) and pd.notna(close[growth]):
                targets[value] = LEG_WEIGHT
                targets[growth] = -LEG_WEIGHT
        return targets
