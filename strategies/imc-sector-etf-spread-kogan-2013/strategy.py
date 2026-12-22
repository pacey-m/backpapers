"""Investment-minus-consumption sector ETF spread.

Paper: Kogan, L. and Papanikolaou, D. (2013), "Firm Characteristics and Stock
Returns: The Role of Investment-Specific Shocks", Review of Financial Studies.
doi:10.1093/rfs/hht026

Rules (meta.json "rules"):
1. Universe: XLK, XLI (investment-goods proxies) and XLP, XLY
   (consumption-goods proxies).
2. At each month-end session, set target weights: +0.25 in each of XLK and
   XLI, and -0.25 in each of XLP and XLY. Gross exposure is 1 and net
   exposure is 0.
3. The weights are fixed with no signal filter, and positions are rebalanced
   monthly back to these weights.
4. No cash is earned on uninvested capital.

Implementation notes
* rebalance = "M": the engine calls weights at each month-end session, and the
  fixed targets are returned every time, so drifted holdings are reset monthly.
  (The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; the same fixed targets are set there.)
* No signal is computed, so prices are not used; lookback = 1 row.
* Cash handling (rule 4) and short borrow costs are applied by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGETS = {"XLK": 0.25, "XLI": 0.25, "XLP": -0.25, "XLY": -0.25}


class Strategy(BaseStrategy):
    universe = ["XLK", "XLI", "XLP", "XLY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: float(w) for t, w in TARGETS.items()}
