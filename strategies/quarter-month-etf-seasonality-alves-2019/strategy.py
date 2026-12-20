"""Month-within-quarter ETF seasonality (long first month, short third month).

Paper: Alves, C. F. F. and Reis, D. A. de C. (2019), "Exposition of evidence for
idiosyncratic versus induced seasonality in ETF performance", Applied Economics
Letters. doi:10.1080/13504851.2019.1606397

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM, EFA, EEM, VNQ, TLT, LQD, HYG, GLD, DBC, XLE, equal
   weight.
2. At each month-end session, identify the calendar month that follows.
3. If the next month is January, April, July or October (first month of a
   quarter), set every ETF weight to +1/12 (gross 1, long).
4. If the next month is March, June, September or December (third month of a
   quarter), set every ETF weight to -1/12 (short).
5. If the next month is February, May, August or November, set all weights to
   0 (cash).
6. Hold the weights for the whole month, then repeat at the next month-end.
   Execution is at the next session close as the engine specifies. There are no
   stops and no leverage beyond gross 1.

Implementation notes
* The "next month" is the decision date's month + 1, with December rolling to
  January. Month-ends are the engine's "M" decision dates.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end. The same rule is applied there, using the month after the
  decision date's month.
* There is no signal, so no warm-up is needed; lookback is kept small. A ticker
  whose latest price is missing (which the engine should never pass) gets weight 0
  rather than having its weight given to the others.
* Holdings drift within the month, as the engine specifies; they are reset to
  exactly +/-1/12 or 0 at each month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ",
           "TLT", "LQD", "HYG", "GLD", "DBC", "XLE"]
WEIGHT = 1.0 / 12.0
LONG_MONTHS = {1, 4, 7, 10}    # first month of a quarter
SHORT_MONTHS = {3, 6, 9, 12}   # third month of a quarter


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        next_month = ctx.date.month % 12 + 1
        if next_month in LONG_MONTHS:
            sign = 1.0
        elif next_month in SHORT_MONTHS:
            sign = -1.0
        else:
            sign = 0.0
        last = prices.iloc[-1]
        return {
            t: (sign * WEIGHT if t in last.index and pd.notna(last[t]) else 0.0)
            for t in self.universe
        }
