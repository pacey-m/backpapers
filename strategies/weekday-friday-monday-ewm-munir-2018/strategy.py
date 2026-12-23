"""Malaysia weekday effect: long Fridays, short Mondays (EWM).

Paper: Munir, Q. and Ching, K. S. (2018), "Revisiting calendar effects in
Malaysian finance stocks market: Evidence from threshold GARCH (TGARCH) model",
Communications in Statistics - Theory and Methods.
doi:10.1080/03610926.2018.1433846

Rules (meta.json "rules"):
1. Instrument: EWM only. Weights are in {+1, 0, -1} of NAV.
2. Trades fill at the next session's close, so the weight is set two sessions
   ahead of the return it is meant to capture.
3. On a decision date that is a Wednesday, set the target weight to +1.0 (long
   EWM). The position is filled at Thursday's close and earns Friday's
   close-to-close return.
4. On a decision date that is a Thursday, set the target weight to -1.0 (short
   EWM). The position is filled at Friday's close and earns Monday's
   close-to-close return.
5. On Monday, Tuesday and Friday decision dates, set the target weight to 0
   (flat).
6. If a holiday shifts the calendar, use the weekday of the decision session
   (Wednesday means long, Thursday means short, else flat).
7. The strategy is in the market about 40% of the time (long about 20%, short
   about 20%) and holds no cash return.
8. Days and months are not specified in the abstract, so the Friday-long /
   Monday-short choice is an assumption.

Implementation notes
* The signal depends only on the weekday of the decision date ctx.date
  (pandas day_of_week: Monday = 0, ..., Friday = 4); prices are not used.
* The target is returned on every session. Returning 0.0 when already flat
  trades nothing, and consecutive sessions never share the same non-zero
  target, so there is no daily rebalancing of a drifted position.
* Around holidays the rule follows the decision session's weekday only (rule 6),
  even if the position then earns a different day's return than intended.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWM"
LONG_WEEKDAY = 2   # Wednesday decision -> long, earns Friday's return
SHORT_WEEKDAY = 3  # Thursday decision -> short, earns Monday's return


class Strategy(BaseStrategy):
    universe = ["EWM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        if weekday == LONG_WEEKDAY:
            return {TICKER: 1.0}
        if weekday == SHORT_WEEKDAY:
            return {TICKER: -1.0}
        return {TICKER: 0.0}
