"""Time-series trend following across futures markets.

Paper: Lalwani, A. (2026), "Beat the Drift, Not Zero: A Catalogue of Null Results
for End-of-Day Trading Signals on the National Stock Exchange of India", Zenodo
(tietiy Working Paper 2026-02). doi:10.5281/zenodo.25542745

Rules (meta.json "rules"):
1. Trade a time-series trend rule, which looks only at each market's own past
   prices, on 16 futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F,
   ZC=F, ZS=F, ZW=F, 6E=F, 6J=F, 6B=F and 6A=F (our choice of markets; the paper
   tests this family on Indian indices).
2. On the last session of each month, compute each market's 12-month return: the
   back-adjusted close on that date divided by the close on the last session of
   the month 12 months earlier, minus 1. No month is skipped (our choice).
3. If the 12-month return is positive, the market's signal is long (+1). If it is
   negative, the signal is short (-1). If it is exactly zero or cannot be
   computed, the signal is flat (0) (our choice).
4. Set each market's target weight to its signal times 1/16 of NAV in notional
   terms, with no volatility scaling, filter or stop. Gross exposure is therefore
   at most 100% of NAV, and the slice of a flat market stays unused (our choice).
5. The signal uses data up to the decision day's close. Trades execute at the
   next session's close and positions are held until the next month-end
   rebalance.

Implementation notes
* The month-end close of an earlier month is its last available close in the
  window. The current endpoint is the close on the decision date itself. (The
  engine's one forced initial decision is not a month-end; there the latest close
  stands in for it.)
* A return "cannot be computed" if either endpoint is missing, or if the earlier
  close is not positive. Such a market gets weight 0 and its slice is not
  redistributed.
* lookback = 300 sessions, enough to reach the month-end 12 months earlier.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = 12


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "SI=F",
        "HG=F", "ZC=F", "ZS=F", "ZW=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.groupby(months).last()
        base_month = months[-1] - RETURN_MONTHS
        target = {ticker: 0.0 for ticker in self.universe}
        if base_month not in month_end.index:
            return target

        current = prices.iloc[-1]
        base = month_end.loc[base_month]
        slice_weight = 1.0 / len(self.universe)
        for ticker in self.universe:
            now_close = float(current[ticker])
            base_close = float(base[ticker])
            if not (math.isfinite(now_close) and math.isfinite(base_close)) or base_close <= 0.0:
                continue
            ret = now_close / base_close - 1.0
            if ret > 0.0:
                target[ticker] = slice_weight
            elif ret < 0.0:
                target[ticker] = -slice_weight
        return target
