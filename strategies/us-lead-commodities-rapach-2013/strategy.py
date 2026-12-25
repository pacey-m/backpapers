"""US equity lead for industrial commodity futures.

Paper: Rapach, D. E., Strauss, J. K. and Zhou, G. (2013), "International Stock
Return Predictability: What Is the Role of the United States?", The Journal of
Finance 68(4), 1633-1662. doi:10.1111/jofi.12041
(Applying the US lead to commodity futures is an extension of ours that the paper
does not test.)

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Signal: the return of ES=F over the past month, computed as its back-adjusted
   close on the current month-end divided by its close on the previous
   month-end, minus 1. ES=F is never traded (weight 0).
3. If the signal is positive, hold a long position of +20% of NAV notional in
   each of CL=F, HO=F, RB=F, HG=F and PA=F (100% gross exposure in total).
4. If the signal is negative, hold a short position of -20% of NAV notional in
   each of the same five futures.
5. If the signal is exactly zero, or there is no previous month-end close for
   ES=F, hold no positions.
6. Weights are reset to these targets at every month-end. There is no volatility
   scaling, leverage adjustment or stop-loss.

Implementation notes
* A month-end close is the last available ES=F close of a calendar month within
  the window. The current one is that of the decision date's month, and the
  previous one is that of the calendar month immediately before it.
* The engine's one forced initial decision is not a month-end. There the latest
  close stands in for the current month-end close.
* A basket market with no valid price on the decision date gets weight 0, and its
  slice is not redistributed.
* Prices are back-adjusted, so they are used only as a ratio.
* lookback = 60 sessions always reaches the previous month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_TICKER = "ES=F"
BASKET = ["CL=F", "HO=F", "RB=F", "HG=F", "PA=F"]
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["ES=F", "CL=F", "HO=F", "RB=F", "HG=F", "PA=F"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        es = prices[SIGNAL_TICKER].dropna()
        month_end = es.groupby(es.index.to_period("M")).last()
        current_month = ctx.date.to_period("M")
        previous_month = current_month - 1
        if current_month not in month_end.index or previous_month not in month_end.index:
            return flat

        previous_close = float(month_end.loc[previous_month])
        if previous_close == 0.0:
            return flat
        signal = float(month_end.loc[current_month]) / previous_close - 1.0

        if signal > 0.0:
            target = SLICE
        elif signal < 0.0:
            target = -SLICE
        else:
            return flat

        latest = prices.iloc[-1]
        weights = dict(flat)
        for ticker in BASKET:
            if np.isfinite(latest[ticker]):
                weights[ticker] = target
        return weights
