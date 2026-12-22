"""Leveraged ETF variance-drag harvest (long index, short 2x LETF).

Paper: Avellaneda, M. and Zhang, S. (2010), "Path-Dependence of Leveraged ETF
Returns", SIAM Journal on Financial Mathematics 1(1), 586-603.
doi:10.1137/090760805

Rules (meta.json "rules"):
1. Two independent pairs, each with equal capital: (SPY, SSO) and (QQQ, QLD).
2. At the last session of each week, set target weights: SPY +0.50, SSO -0.25,
   QQQ +0.50, QLD -0.25 (gross exposure 1.5, net beta approximately 0 per pair).
3. Weights are reset to these targets every week, so the hedge ratio is
   restored after drift.
4. No signal filter: the position is always on. Cash earns nothing.

Implementation notes
* rebalance = "W": the engine calls weights on the last session of each week
  (plus one forced initial decision), and the same constant targets are
  returned every time, which resets any drift since the last rebalance.
* Prices are not used; lookback is minimal. Adjusted closes mean distributions
  are included in returns. Short borrow fees are not modelled by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGETS = {"SPY": 0.50, "SSO": -0.25, "QQQ": 0.50, "QLD": -0.25}


class Strategy(BaseStrategy):
    universe = ["SPY", "SSO", "QQQ", "QLD"]
    rebalance = "W"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: float(w) for t, w in TARGETS.items()}
