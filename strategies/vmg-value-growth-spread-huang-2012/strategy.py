"""Value minus growth spread (China B/M premium, US ETF proxy).

Paper: Huang, Y., Yang, J. and Zhang, Y. (2012), "Value premium in the Chinese
stock market: free lunch or paid lunch?", Applied Financial Economics.
doi:10.1080/09603107.2012.720010

Rules (meta.json "rules"):
1. At each month-end decision date, set the target weight of IWD (Russell 1000
   Value ETF) to +0.5 and of IWF (Russell 1000 Growth ETF) to -0.5.
2. The position is always on, so the portfolio is dollar-neutral with gross
   exposure 1.0. Rebalance back to these weights every month-end.
3. No other instruments are held; the remaining capital is idle cash that
   earns nothing.

Implementation notes
* The weights are constant and do not depend on prices. Every decision returns
  them, including the engine's forced first decision (not a month-end), so the
  spread is on from the start of the backtest.
* Between month-ends the legs drift with prices; the engine resets them to
  +0.5 / -0.5 at each month-end.
* lookback is minimal (1 session) because no signal is computed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 0.5    # IWD (value)
SHORT_WEIGHT = -0.5  # IWF (growth)


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"IWD": LONG_WEIGHT, "IWF": SHORT_WEIGHT}
