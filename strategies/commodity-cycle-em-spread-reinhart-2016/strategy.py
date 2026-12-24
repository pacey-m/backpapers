"""Commodity super-cycle regime: emerging vs US equity spread.

Paper: Reinhart, C., Reinhart, V. R. and Trebesch, C. (2016), "Global Cycles:
Capital Flows, Commodities, and Sovereign Defaults, 1815-2015", American
Economic Review. doi:10.2139/ssrn.2744551

Rules (meta.json "rules"):
1. At each month-end, take the last 11 month-end closes of DBC (the current one
   and the 10 before it) and compute their simple average, i.e. a 10-month SMA
   of month-end closes (the current close plus 9 prior, 10 values).
2. Regime = boom if the DBC month-end close is above its 10-month SMA,
   otherwise bust.
3. Boom: weight +0.5 EEM and -0.5 SPY. Bust: weight -0.5 EEM and +0.5 SPY.
   DBC weight is always 0.
4. Gross exposure is 1.0 and net exposure is 0. Rebalance monthly and trade at
   the next close.
5. If fewer than 10 month-end closes are available, hold no position.

Implementation notes
* Rule 1 is self-contradictory (11 closes vs "10 values"). We take the simplest
  reading consistent with the name "10-month SMA" and with rule 5: the average
  of the 10 most recent month-end closes (the current one plus the 9 before it).
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest row. (The engine's forced initial
  decision is not a month-end; there the latest close stands in for it.)
* "Above" is strict: a close equal to the SMA counts as bust.
* DBC is the signal only and always gets weight 0.
* lookback = 260 sessions (about 12 months) always contains at least 10
  month-ends; if fewer are available, or a value is missing, weights are zero.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "DBC"
EM = "EEM"
US = "SPY"
SMA_MONTHS = 10
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["DBC", "EEM", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {SIGNAL: 0.0, EM: 0.0, US: 0.0}
        dbc = prices[SIGNAL].dropna()
        if dbc.empty:
            return flat
        month_end = dbc.groupby(dbc.index.to_period("M")).last()
        if len(month_end) < SMA_MONTHS:
            return flat
        sma = float(month_end.iloc[-SMA_MONTHS:].mean())
        close = float(month_end.iloc[-1])
        if not (math.isfinite(sma) and math.isfinite(close)):
            return flat
        if close > sma:
            return {SIGNAL: 0.0, EM: LEG, US: -LEG}
        return {SIGNAL: 0.0, EM: -LEG, US: LEG}
