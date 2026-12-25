"""January small-cap versus large-cap spread.

Paper: Husodo, Z. A. and Awwaliyah, I. N. (2019), "The Extended Fama-French Three
Factor Model : Revisited", Indonesian Capital Market Review 10(2).
doi:10.21002/icmr.v10i2.11181
(The trading rule is derived from the paper's January-effect check; the paper
itself proposes no strategy.)

Rules (meta.json "rules"):
1. Decisions are made at the close of the last session of each month.
2. At the December month-end, set the target weights to +100% IWM and -100% SPY
   (gross exposure 200%, net zero).
3. At the January month-end, set both weights to 0, closing the spread.
4. At every other month-end (February to November), both weights are 0 and the
   portfolio is entirely in cash.
5. There is no other signal, filter, volatility scaling or stop-loss. The
   position is not rebalanced between the December and January month-end
   decisions.
6. Orders fill at the close of the session after the decision, so the spread is
   held from the close of the first January session to the close of the first
   February session. The strategy is out of the market about eleven months of
   the year.

Implementation notes
* Only the decision date is used; no price history is needed, so lookback = 1.
* The spread is opened only when the decision date is a December month-end. A
  decision that is not a month-end (such as the engine's forced initial one)
  stays in cash, even if it falls in December.
* Monthly rebalancing means no call, and so no trade, between the December and
  January month-ends. The engine handles execution lag, costs and borrow fees.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 12
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_month_end and ctx.date.month == ENTRY_MONTH:
            return {"IWM": LONG_WEIGHT, "SPY": SHORT_WEIGHT}
        return {"IWM": 0.0, "SPY": 0.0}
