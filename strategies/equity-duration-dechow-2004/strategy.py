"""Short-duration minus long-duration equities (value-growth proxy).

Paper: Dechow, P., Sloan, R. G. and Soliman, M. T. (2004), "Implied Equity
Duration: A New Measure of Equity Risk", Review of Accounting Studies 9,
197-228. doi:10.1023/b:rast.0000028186.44328.3f

Rules (meta.json "rules"):
1. Instruments: IWD (large-cap value) and IWN (small-cap value) stand for
   short-duration stocks. IWF (large-cap growth) and IWO (small-cap growth)
   stand for long-duration stocks.
2. On the last session of each month, set target weights of +0.5 in IWD, +0.5 in
   IWN, -0.5 in IWF and -0.5 in IWO.
3. The portfolio is therefore 100% long short-duration proxies and 100% short
   long-duration proxies (gross exposure 2, net zero), with large and small caps
   weighted equally.
4. No timing signal, volatility scaling or other filter is applied. The monthly
   rebalance only restores the target weights.
5. If any of the four ETFs has no price on the decision date, hold no positions.

Implementation notes
* "Has no price" means the ETF's close in the last row of ``prices`` (the
  decision date) is missing or not finite.
* The engine's one forced initial decision is not a month-end; it receives the
  same target weights, so the portfolio is invested when reporting starts.
* The weights are exact binary fractions, so gross exposure is exactly 2.0.
* lookback = 1: only the decision date's close is needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEIGHTS = {"IWD": 0.5, "IWN": 0.5, "IWF": -0.5, "IWO": -0.5}


class Strategy(BaseStrategy):
    universe = ["IWD", "IWN", "IWF", "IWO"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if not all(t in close.index and np.isfinite(close[t]) for t in self.universe):
            return {}
        return dict(TARGET_WEIGHTS)
