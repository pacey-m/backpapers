"""Lottery anomaly among capital-loss stocks (MAX long-short).

Paper: An, L., Wang, H., Wang, J. and Yu, J. (2019), "Lottery-Related Anomalies:
The Role of Reference-Dependent Preferences", Management Science.
doi:10.1287/mnsc.2018.3205

Rules (meta.json "rules"):
1. Trade monthly. At the last session of each month, consider the S&P 500
   members on that date. A stock is eligible if it has at least 10 daily returns
   in that calendar month and a valid capital gains overhang (below).
2. Build weekly closes from the adjusted daily closes: the last close of each
   calendar week. The week that contains the decision date is the last week of
   the month, ending at the decision date even if the week is not over.
3. Reference price: let week t be that last week and P(t-n) the weekly close n
   weeks before it, for n = 1 to 139, using as many of these weeks as the price
   history holds. Give P(t-n) the weight V*(1-V)^(n-1), with V = 0.0162 for
   every stock. Divide the weighted sum by the sum of the weights used. Require
   at least 80 of these weekly closes.
4. Capital gains overhang: CGO = (P(t-1) - reference price) / P(t-1).
5. MAX = the largest single daily close-to-close return of the stock within the
   calendar month ending on the decision date.
6. Sort the eligible stocks into quintiles by CGO, and independently into
   quintiles by MAX, using all eligible stocks for both sets of breakpoints.
7. Within the lowest CGO quintile, go long the stocks in the lowest MAX quintile
   and short the stocks in the highest MAX quintile. Each leg is equal-weighted,
   +100% of NAV long and -100% short. All other stocks get zero weight; if
   either leg is empty, hold nothing.
8. Hold the positions for one month, then re-form at the next month-end.

Implementation notes
* lookback = 500 sessions, the most the index price history (from 2016) can fill
  at the start of the backtest. This is about 104 weekly closes, so the
  139-week cap in rule 3 is never reached, including in later years.
* Missing closes are not forward-filled. A missing weekly close is skipped and
  the reference-price weights are renormalised over those present. P(t-1) and
  the decision date's close must both be present.
* The first session's return in a month is measured against the previous
  month's last close.
* Quintiles come from ranks, with ties broken by ticker order.
* Each leg is scaled by a hair under 100% so that floating-point error cannot
  push gross exposure above 2.
* The engine's forced initial decision is not a month-end; MAX then uses the
  month to date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TURNOVER = 0.0162
MAX_WEEKS = 139
MIN_WEEKS = 80
MIN_DAILY_RETURNS = 10
QUINTILES = 5
LEG_GROSS = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices.groupby(prices.index.to_period("W-SUN")).last()
        past = weekly.iloc[:-1].iloc[-MAX_WEEKS:]  # weeks t-139 ... t-1
        if len(past) < MIN_WEEKS:
            return {}

        # Reference price: newest week first, so row n-1 is P(t-n).
        values = past.to_numpy(dtype=float)[::-1]
        present = np.isfinite(values)
        decay = TURNOVER * (1.0 - TURNOVER) ** np.arange(len(past), dtype=float)
        total = decay @ present.astype(float)
        weighted = decay @ np.where(present, values, 0.0)
        reference = pd.Series(weighted / np.where(total > 0.0, total, np.nan), index=past.columns)
        week_count = pd.Series(present.sum(axis=0), index=past.columns)

        lagged = past.iloc[-1]  # P(t-1)
        cgo = (lagged - reference) / lagged

        returns = prices / prices.shift(1) - 1.0
        in_month = prices.index.to_period("M") == ctx.date.to_period("M")
        month_returns = returns.loc[in_month]
        max_return = month_returns.max()

        eligible = (
            (month_returns.count() >= MIN_DAILY_RETURNS)
            & (week_count >= MIN_WEEKS)
            & cgo.notna()
            & max_return.notna()
            & prices.iloc[-1].notna()
        )
        names = sorted(eligible[eligible].index)
        count = len(names)
        if count == 0:
            return {}

        cgo_rank = cgo.loc[names].rank(method="first")
        max_rank = max_return.loc[names].rank(method="first")
        low_cgo = cgo_rank * QUINTILES <= count
        low_max = max_rank * QUINTILES <= count
        high_max = max_rank * QUINTILES > (QUINTILES - 1) * count

        longs = [t for t in names if low_cgo[t] and low_max[t]]
        shorts = [t for t in names if low_cgo[t] and high_max[t]]
        if not longs or not shorts:
            return {}

        target = {t: LEG_GROSS / len(longs) for t in longs}
        target.update({t: -LEG_GROSS / len(shorts) for t in shorts})
        return target
