"""Quality premium via a QUAL-minus-SPY ETF spread.

Paper: Hsu, J. C., Kalesnik, V. and Kose, E. (2019), "What Is Quality?",
Financial Analysts Journal. doi:10.1080/0015198x.2019.1567194

Rules (meta.json "rules"):
1. Each month-end, set the target weight of QUAL to +1.0 and the target weight
   of SPY to -1.0 (gross exposure 2.0, net zero).
2. The weights are the same every month. Monthly rebalancing just resets them
   to these values after drift.
3. No other instruments are used.

Implementation notes
* The weights are constant, so prices are not used. The engine's forced initial
  decision (not a month-end) sets the same weights.
* Gross exposure is exactly 2.0, the engine's maximum. Between rebalances the
  legs drift, and the next month-end resets them to +1/-1.
* lookback = 2 sessions: no signal needs history.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["QUAL", "SPY"]
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"QUAL": LONG_WEIGHT, "SPY": SHORT_WEIGHT}
