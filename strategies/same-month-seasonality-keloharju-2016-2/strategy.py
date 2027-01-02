"""Same-calendar-month stock return seasonality (long-short).

Paper: Keloharju, M., Linnainmaa, J. T. and Nyberg, P. M. (2016), "Return
Seasonalities", The Journal of Finance 71(4), 1557-1590. doi:10.1111/jofi.12398

Rules (meta.json "rules"):
1. The universe on each decision date is the set of S&P 500 members on that date.
   Decisions are made on the last session of each month and set the portfolio for
   the following calendar month (the target month).
2. For each current member, take the adjusted close on the last session of every
   month and compute simple monthly returns from one month-end close to the next,
   using all history available up to the decision date. A month with a missing
   month-end close at either end has no return.
3. Demean the returns month by month: from each stock's return subtract the
   equal-weighted average (our choice) return of all current members that have a
   return in that month.
4. A stock's signal is the average of its demeaned returns in the target calendar
   month over the previous 20 years. Where fewer than 20 years exist, use all that
   are available.
5. A stock is eligible only if it has at least five years of history, taken as at
   least 60 monthly returns up to the decision date (our reading), at least one
   earlier return in the target calendar month, and a market value on the decision
   date. If fewer than 100 stocks are eligible (our choice), hold only cash.
6. Rank the eligible stocks on the signal. Buy the top decile and short the bottom
   decile, each holding one tenth of the eligible stocks rounded to the nearest
   whole number, with breakpoints taken over the eligible members (our choice).
7. Value-weight each decile by market value on the decision date. The long side
   sums to +100% of NAV and the short side to -100%. Hold for the target month and
   form both portfolios again at the next month-end.

Implementation notes
* expanding = True: `prices` holds all history since 2016. lookback = 1260
  sessions (about five years) is what the first decision needs. The first month
  with enough 60-return histories is around the end of January 2021.
* A month-end close is the price in the month's last session row, with no
  forward filling, so a missing price there leaves the adjacent returns empty.
* The engine's forced initial decision may not be a month-end. It then forms the
  portfolio of the last month-end: the unfinished month is dropped and the target
  is the decision date's own month. Market values are those of the decision date.
* "One tenth rounded to the nearest whole number" rounds halves up.
* Ties in the signal are broken by ticker.
* A market value must be finite and positive. It is the whole company's value for
  each share class, as the engine reports it.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_YEARS = 20
MIN_MONTHLY_RETURNS = 60
MIN_ELIGIBLE = 100
DECILES = 10


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 1260
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("M")
        month_close = prices.loc[~periods.duplicated(keep="last")]
        if ctx.is_month_end:
            target_month = ctx.date.month % 12 + 1
        else:
            month_close = month_close.iloc[:-1]
            target_month = ctx.date.month

        month_close = month_close.where(month_close > 0.0)
        returns = (month_close / month_close.shift(1) - 1.0).iloc[1:]
        demeaned = returns.sub(returns.mean(axis=1), axis=0)
        signal = demeaned.loc[demeaned.index.month == target_month].iloc[-SIGNAL_YEARS:].mean()

        cap = ctx.accounts.market_cap.reindex(prices.columns)
        eligible = (
            (returns.count() >= MIN_MONTHLY_RETURNS)
            & signal.notna()
            & np.isfinite(cap)
            & (cap > 0.0)
        )
        names = sorted(prices.columns[eligible.to_numpy()])
        if len(names) < MIN_ELIGIBLE:
            return {}

        size = int(math.floor(len(names) / DECILES + 0.5))
        ranked = signal.loc[names].sort_values(kind="stable")
        longs = cap.loc[ranked.index[-size:]]
        shorts = cap.loc[ranked.index[:size]]

        target = {t: float(w) for t, w in (longs / longs.sum()).items()}
        target.update({t: float(-w) for t, w in (shorts / shorts.sum()).items()})
        return target
