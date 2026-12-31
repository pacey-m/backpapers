"""10-day moving-average timing of volatility deciles (high minus low).

Paper: Lutey, M. (2022), "Robust Testing for Bollinger Band, Moving Average and
Relative Strength Index", Journal of Finance Issues 20(1).
doi:10.58886/jfi.v20i1.3218

Rules (meta.json "rules"):
1. Universe and sort: among the S&P 500 members on the decision date, compute
   each stock's standard deviation of daily returns over the previous calendar
   year (the year before the decision date's year). Only stocks with at least
   200 daily returns in that year are eligible (our choice). Rank them by this
   volatility and split them into 10 groups of near-equal size; decile 1 is the
   least volatile and decile 10 the most volatile.
2. The sort uses the previous calendar year only, so it changes once a year, at
   the first decision date of each new year. Between those dates, membership
   changes in the index are handled by re-ranking the current members on the
   same previous-year volatility (our choice).
3. For decile 10 and decile 1 separately, build an equal-weighted price index:
   each day's index return is the simple average of the daily returns of the
   decile's stocks, compounded over time. The last 10 index values are computed
   with the decile's current stocks (our choice).
4. Every session, for each of the two indexes, compute the 10-day simple moving
   average: the mean of the current index value and the 9 before it.
5. A decile is 'in' when its current index value is strictly above its own
   10-day average, and 'out' otherwise. The two deciles are judged independently.
6. High minus low: if decile 10 is in, hold its stocks long with equal weights
   adding to +100% of NAV. If decile 1 is in, hold its stocks short with equal
   weights adding to -100% of NAV. Gross exposure is therefore at most 200%.
7. A leg that is out has zero weight and its capital stays in cash.
8. Decide at every daily close and trade at the next session's close. Equal
   weights within each leg are reset at every decision.

Implementation notes
* Daily returns are close / previous close - 1, with no forward-filling across
  gaps. The volatility is the sample standard deviation of the returns dated in
  year Y-1 (Y = the decision date's year).
* lookback = 500 sessions, about the most the index price history allows. In the
  last few sessions of a year the window no longer reaches the first few
  sessions of Y-1, so the volatility then uses the Y-1 returns still in the
  window (the 200-return minimum still applies).
* Only stocks with a close on the decision date are eligible. Ties in volatility
  are broken by ticker. np.array_split makes the 10 groups.
* Each decile index starts at 1.0 and compounds the last 9 cross-sectional mean
  returns (missing returns ignored), giving 10 values.
* If fewer than 100 stocks are eligible (e.g. the previous year is not in the
  window), nothing is held.
* Each leg's total is a hair under 100% so that floating-point rounding cannot
  push gross exposure above 200%.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_RETURNS = 200
MIN_ELIGIBLE = 100
N_GROUPS = 10
SMA_DAYS = 10
LEG_GROSS = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in prices.columns}

        returns = prices / prices.shift(1) - 1.0
        previous_year = returns.loc[returns.index.year == ctx.date.year - 1]
        eligible = (previous_year.count() >= MIN_RETURNS) & prices.iloc[-1].notna()
        volatility = previous_year.std().loc[eligible]
        if len(volatility) < MIN_ELIGIBLE:
            return target

        ranked = volatility.sort_index().sort_values(kind="stable")
        groups = np.array_split(np.arange(len(ranked)), N_GROUPS)
        low_vol = ranked.index[groups[0]]
        high_vol = ranked.index[groups[-1]]

        for members, leg in ((high_vol, LEG_GROSS), (low_vol, -LEG_GROSS)):
            if self._is_in(returns[members]):
                for ticker in members:
                    target[ticker] = leg / len(members)
        return target

    @staticmethod
    def _is_in(member_returns: pd.DataFrame) -> bool:
        """True if the decile's equal-weighted index is above its 10-day average."""
        daily = member_returns.iloc[-(SMA_DAYS - 1):].mean(axis=1).to_numpy()
        index = np.concatenate(([1.0], np.cumprod(1.0 + daily)))
        return bool(index[-1] > index.mean())
