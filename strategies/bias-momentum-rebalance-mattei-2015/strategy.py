"""Momentum-biased annual rebalancing of eight asset classes (monthly version).

Paper: Mattei, M. D. and Mattei, N. (2015), "Analysis of fixed and biased asset
allocation rebalancing strategies", Managerial Finance.
doi:10.1108/mf-10-2015-0264

Rules (meta.json "rules"):
1. Universe: SPY, IWM, EFA, EEM, AGG, TLT, VNQ, GLD, DBC.
2. At each month-end, compute each ETF's trailing 12-month return from
   month-end closes (close now / close 12 months ago minus 1).
3. Rank the ETFs by this return and select the top 4.
4. Among the selected ETFs, keep only those with positive trailing return.
5. Weight each kept ETF by 25% (1/4 of NAV); the remainder of the capital
   stays in cash.
6. Positions are re-set at every month-end, long only, no leverage.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the latest row, so it is "close now"; the close
  12 months ago is the month-end close 12 month-ends earlier.
  (The engine's one forced initial decision is not a month-end; there the latest
  close stands in for "close now".)
* "Positive" means strictly greater than zero. If no selected ETF is positive,
  the portfolio is all cash.
* Ties in the ranking are broken by the order of the universe list, so the
  result is deterministic. An ETF with a missing or non-finite return is not
  ranked; if there are fewer than 13 month-ends in the window, no weights
  (all cash) are returned.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_MONTHS = 12
TOP_N = 4
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "EFA", "EEM", "AGG", "TLT", "VNQ", "GLD", "DBC"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MOM_MONTHS + 1:
            return {}
        now = month_end.iloc[-1]
        past = month_end.iloc[-(MOM_MONTHS + 1)]

        returns: list[tuple[float, int, str]] = []
        for i, t in enumerate(self.universe):
            p_now, p_past = float(now[t]), float(past[t])
            if not (math.isfinite(p_now) and math.isfinite(p_past)) or p_past <= 0.0:
                continue
            returns.append((-(p_now / p_past - 1.0), i, t))

        selected = sorted(returns)[:TOP_N]
        return {t: SLICE for neg_ret, _, t in selected if -neg_ret > 0.0}
