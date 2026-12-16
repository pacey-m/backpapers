"""One-month short-term reversal, decile long-short on the S&P 500.

Paper: Eom, C. (2026), "Cross-Sectional Momentum and Idiosyncratic Momentum:
Different Portfolios, Same Phenomenon", SSRN. doi:10.2139/ssrn.7766358

Rules (meta.json "rules"):
1. Universe: S&P 500 members as of each month-end decision date.
2. At each last session of the month, compute each stock's total return over
   the previous month: close at this month-end divided by close at the previous
   month-end, minus 1. Drop stocks with missing prices.
3. Rank stocks by this return. Go long the bottom decile (lowest returns) in
   equal weights totalling +0.5 of NAV, and short the top decile in equal
   weights totalling -0.5 of NAV (gross exposure 1.0, dollar neutral).
4. Hold until the next month-end, then recompute and rebalance fully. No stops.
5. Number of stocks per decile is floor(N/10), at least 1.

Implementation notes
* Month-end closes are the closes on the last session of each calendar month in
  the window (taken from that exact row, not the last non-missing value, so a
  stock without a price on either month-end is dropped). The decision date is
  the latest "month-end" row. The engine's forced first decision is not a
  month-end; there the latest close stands in for the current month-end.
* If the window holds no previous month-end, or fewer than 2 stocks have a
  return, the strategy holds nothing.
* Ties in the ranking are broken by ticker so the result is deterministic.
* lookback = 60 sessions always contains the previous month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_GROSS = 0.5
SHORT_GROSS = 0.5
DECILE = 10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        dates = prices.index.to_series()
        month_ends = dates.groupby(prices.index.to_period("M")).max()
        if len(month_ends) < 2:
            return {}
        cur = prices.loc[month_ends.iloc[-1]]
        prev = prices.loc[month_ends.iloc[-2]]
        valid = cur.notna() & prev.notna() & (prev > 0) & (cur > 0)
        ret = (cur[valid] / prev[valid] - 1.0).replace([np.inf, -np.inf], np.nan).dropna()
        n_total = len(ret)
        if n_total < 2:
            return {}
        n = max(n_total // DECILE, 1)

        ranked = pd.DataFrame({"ret": ret.to_numpy(), "ticker": ret.index.astype(str)})
        ranked = ranked.sort_values(["ret", "ticker"], kind="mergesort")
        losers = ranked["ticker"].iloc[:n].tolist()
        winners = ranked["ticker"].iloc[-n:].tolist()

        out: dict[str, float] = {}
        for t in losers:
            out[t] = LONG_GROSS / n
        for t in winners:
            out[t] = -SHORT_GROSS / n
        return out
