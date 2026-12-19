"""Recognition heuristic fade: equal-weight minus cap-weight S&P 500.

Paper: Lobão, J., Pacheco, L. and Pereira, C. (2017), "The use of the
recognition heuristic as an investment strategy in European stock markets",
Journal of Economics, Finance and Administrative Science.
doi:10.1108/jefas-01-2017-0013

Rules (meta.json "rules"):
1. At each month-end session, set target weights of +1.0 in RSP and -1.0 in
   SPY (gross exposure 2, near market-neutral).
2. Hold the weights unchanged until the next month-end. No signal filter is
   applied, so the strategy is always invested.
3. Trades execute at the next session's close.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on each month-end session (plus
  one forced initial decision before reporting starts, which is not a
  month-end), and the trade executes at the next session's close (rule 3,
  handled by the engine).
* Rule 1 is read as resetting both legs to exactly +1.0 / -1.0 of NAV at every
  month-end, so any drift during the month is rebalanced away then. Between
  month-ends the positions drift with prices and are not traded (rule 2).
* No signal is computed, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 1.0    # RSP, equal-weight S&P 500
SHORT_WEIGHT = -1.0  # SPY, cap-weight S&P 500


class Strategy(BaseStrategy):
    universe = ["RSP", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"RSP": LONG_WEIGHT, "SPY": SHORT_WEIGHT}
