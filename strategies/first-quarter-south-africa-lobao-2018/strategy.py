"""First-quarter effect in South African equities.

Paper: Lobão, J. (2018), "Are African Stock Markets Inefficient? New Evidence on
Seasonal Anomalies", Scientific Annals of Economics and Business 65(3), 283-301.
doi:10.2478/saeb-2018-0023

The paper measures the quarterly pattern but tests no trade on it. The trading
rule is ours.

Rules (meta.json "rules"):
1. Trade a single instrument, EZA, as the stand-in for the South African
   FTSE/JSE All Share index (our choice of instrument). There is no lookback,
   price signal, filter or stop.
2. On the last session of December, January and February, set the target weight
   of EZA to 100% of NAV, so that the position is held over the first quarter
   (the quarter is the paper's finding; the long trade, the full weight and the
   month-end timing are our choice). Orders fill at the next session's close.
3. On the last session of every other month (March through November), set the
   target weight of EZA to 0% and hold cash, which earns nothing (our choice).
   The strategy is therefore expected to be out of the market about three
   quarters of the time.

Implementation notes
* The target depends only on the calendar, so lookback is a single row.
* The explicit target is returned at every month-end, including the repeated
  100% at the ends of January and February.
* The engine's forced initial decision is usually not a month-end. There the
  target set at the previous month-end applies (the rules change the position
  only on the last session of a month).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_MONTHS = (12, 1, 2)  # month-ends that set the position for January to March
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = ctx.date.month
        if not ctx.is_month_end:
            month = 12 if month == 1 else month - 1  # month of the latest month-end
        return {"EZA": LONG_WEIGHT if month in LONG_MONTHS else 0.0}
