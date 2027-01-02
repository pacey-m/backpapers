"""Momentum among high-volatility stocks.

Paper: Pettersson, J. (2015), "Essays on Momentum and Risk", doctoral thesis,
Publications of the Hanken School of Economics no. 289.
http://hdl.handle.net/10138/155628

Rules (meta.json "rules"):
1. On the last session of each month, take the stocks that are S&P 500 members
   on that date and have a month-end close at each of the previous 12 month-ends
   as well as at the current one.
2. Before ranking, remove real estate investment trusts, identified by SIC
   industry code 6798, because the paper keeps only ordinary common shares (CRSP
   share codes 10 and 11). A stock with no industry code is kept (our choice).
   Other financial companies stay in.
3. Past return: the month-end close one month ago divided by the month-end close
   12 months ago, minus 1. This covers a 12-month evaluation window with the most
   recent month left out, so 11 monthly returns (our reading).
4. Volatility: the sample standard deviation of the same 11 monthly returns.
5. Sort the stocks into five equal-sized groups on past return. Then, separately
   inside each return group, sort on volatility into three equal-sized groups.
6. Buy the highest-volatility third of the top return group and short the
   highest-volatility third of the bottom return group, equally weighted within
   each side, with 100% of NAV long and 100% short (the size of each side is our
   choice).
7. Hold the positions for one month and form the whole portfolio again at the
   next month-end.

Implementation notes
* A month-end close is the close on the last session of each calendar month in
  the window (not an earlier close when that one is missing). The decision date's
  close is the last row. At the engine's one forced initial decision, which is
  not a month-end, the latest close stands in for the current month-end.
* Group sizes that do not divide evenly follow numpy.array_split (earlier groups
  get the extra stock). Ties in past return or volatility are broken by ticker.
* If fewer than 30 stocks are eligible, hold nothing (a guard against
  degenerate data).
* Each side is scaled to just under 100% so that floating-point rounding cannot
  push gross exposure above 2.
* lookback = 300 sessions always contains the 13 month-ends needed.
* The company accounts are used only for the industry (SIC) code.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS = 13          # the current month-end and the 12 before it
REIT_SIC = 6798
RETURN_GROUPS = 5
VOL_GROUPS = 3
MIN_STOCKS = 30
SIDE = 1.0 - 1e-9        # 100% of NAV per side, less a rounding margin


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]
        if len(month_end) < MONTH_ENDS:
            return {}
        window = month_end.iloc[-MONTH_ENDS:]

        industry = pd.to_numeric(ctx.accounts.industry.reindex(prices.columns), errors="coerce")
        complete = window.notna().all(axis=0)
        eligible = sorted(t for t in prices.columns if complete[t] and industry[t] != REIT_SIC)
        if len(eligible) < MIN_STOCKS:
            return {}

        # Closes from 12 month-ends ago up to one month-end ago (the latest month is left out).
        closes = window[eligible].iloc[:-1].to_numpy(dtype=float)
        past_return = closes[-1] / closes[0] - 1.0
        volatility = np.std(closes[1:] / closes[:-1] - 1.0, axis=0, ddof=1)

        by_return = np.argsort(past_return, kind="stable")
        return_groups = np.array_split(by_return, RETURN_GROUPS)
        longs = self._most_volatile(return_groups[-1], volatility)
        shorts = self._most_volatile(return_groups[0], volatility)

        target = {eligible[i]: SIDE / len(longs) for i in longs}
        target.update({eligible[i]: -SIDE / len(shorts) for i in shorts})
        return target

    @staticmethod
    def _most_volatile(group: np.ndarray, volatility: np.ndarray) -> np.ndarray:
        members = np.sort(group)  # ticker order, so ties in volatility break by ticker
        ordered = members[np.argsort(volatility[members], kind="stable")]
        return np.array_split(ordered, VOL_GROUPS)[-1]
