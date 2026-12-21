"""Tactical Asset Allocation Revisited: 13 asset classes with a 10-month moving average.

Paper: Faber, M. (2018), "A Quantitative Approach to Tactical Asset Allocation
Revisited 10 Years Later", The Journal of Portfolio Management 44(2), 156-167.
doi:10.3905/jpm.2018.44.2.156

Rules (meta.json "rules"):
1. Portfolio has 13 equal slices of 1/13 each, one per ETF: VTI, EFA, EEM, IEF,
   TLT, LQD, BWX, TIP, HYG, DBC, GLD, VNQ, RWX.
2. At each month-end session, take each ETF's last adjusted close of each of the
   last 10 months (the current month-end close and the nine before).
3. Compute the simple average of those 10 month-end closes.
4. If the ETF's current close is above that average, its target weight is 1/13;
   otherwise its weight is 0 and the slice stays in cash.
5. Cash earns nothing. No leverage and no shorts. Weights are held until the
   next month-end.
6. The strategy is expected to be partly or fully in cash a meaningful share of
   the time, especially in bear markets.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the last row, so it is the current month-end close.
  The window's first month may be partial, but its last row is still that
  month's last session, so it is a true month-end close.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; there the latest close stands in for the current month-end.
* An ETF with fewer than 10 month-end closes in the window (or a NaN close) gets
  weight 0. lookback = 260 sessions (about 12 months) normally covers 10.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
TICKERS = ["VTI", "EFA", "EEM", "IEF", "TLT", "LQD", "BWX",
           "TIP", "HYG", "DBC", "GLD", "VNQ", "RWX"]
SLICE = 1.0 / len(TICKERS)


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            series = prices[t].dropna()
            if series.empty:
                out[t] = 0.0
                continue
            month_end = series.groupby(series.index.to_period("M")).last()
            if len(month_end) < SMA_MONTHS:
                out[t] = 0.0
                continue
            sma = float(month_end.iloc[-SMA_MONTHS:].mean())
            close = float(series.iloc[-1])
            out[t] = SLICE if close > sma else 0.0
        return out
