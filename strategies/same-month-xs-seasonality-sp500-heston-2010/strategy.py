"""Same-calendar-month cross-sectional seasonality (S&P 500 long-short).

Paper: Heston, S. L. and Sadka, R. (2010), "Seasonality in the Cross Section of
Stock Returns: The International Evidence", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109010000451

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using adjusted closes.
   Decide on the last session of each month.
2. For the target month m (the calendar month that follows the decision date),
   look at the same calendar month in each of the previous years available
   (lag 1 year up to 2 years, limited by the roughly 500-session history).
3. For each past occurrence, compute each stock's return over that calendar
   month (last close of the month over last close of the prior month) minus the
   cross-sectional mean (equal-weight average) return of all stocks that month.
4. The seasonal signal is the average of these excess returns over the
   available past occurrences; require at least 1 occurrence and a full price
   record for it, else exclude the stock.
5. Rank stocks by signal. Go long the top 20% equally weighted (total +1.0) and
   short the bottom 20% equally weighted (total -1.0). Gross exposure 2.0.
6. Hold until the next month-end, then recompute.

Implementation notes
* A month's close is the close on the last session of that month present in the
  window (NaN kept, not back-filled). Every month in the window except the
  decision month is complete, so its last row is the true month-end session.
* An occurrence (same calendar month, 12 or 24 months before the target month)
  is used only if both it and the month before it appear in the window. With
  lookback = 500 sessions (the limit of the index price history) the lag-2-year
  occurrence is usually NOT complete (its prior month-end is ~504 sessions
  back), so in practice the signal is mostly the lag-1-year occurrence. The code
  uses lag 2 whenever it is fully available.
* "Full price record": a stock counts for an occurrence only if it has a price
  on every session of that month and at the prior month-end. The
  cross-sectional mean is the equal-weight mean of the returns of all such
  stocks among today's members (current columns only).
* The signal is the mean of the available excess returns per stock (at least
  one occurrence); stocks without any are excluded.
* Bucket size n = floor(20% of the ranked stocks), at least 1; ties are broken
  by ticker. With fewer than 2 ranked stocks the portfolio is flat.
* The forced first decision is not a month-end; the target month is still the
  month after the decision date's month.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LAGS_YEARS = (1, 2)
QUANTILE = 0.20
SIDE_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("M")
        is_last = np.append(np.asarray(periods[1:] != periods[:-1]), True)
        month_end = prices.loc[is_last].set_axis(periods[is_last], axis=0)

        target = pd.Timestamp(ctx.date).to_period("M") + 1
        excess_list = []
        for lag in LAGS_YEARS:
            occ = target - 12 * lag
            prev = occ - 1
            if occ not in month_end.index or prev not in month_end.index:
                continue
            occ_rows = prices.loc[np.asarray(periods == occ)]
            prev_close = month_end.loc[prev]
            full = occ_rows.notna().all() & prev_close.notna() & (prev_close > 0)
            ret = (month_end.loc[occ] / prev_close - 1.0).where(full)
            ret = ret.replace([np.inf, -np.inf], np.nan)
            if ret.notna().sum() == 0:
                continue
            excess_list.append(ret - ret.mean())

        if not excess_list:
            return {}
        signal = pd.concat(excess_list, axis=1).mean(axis=1).dropna()
        if len(signal) < 2:
            return {}

        ranked = (
            pd.DataFrame({"ticker": signal.index.astype(str), "sig": signal.to_numpy()})
            .sort_values(["sig", "ticker"], ascending=[False, True], kind="mergesort")
        )
        n = max(1, int(math.floor(QUANTILE * len(ranked))))
        n = min(n, len(ranked) // 2)
        longs = list(ranked["ticker"].iloc[:n])
        shorts = list(ranked["ticker"].iloc[-n:])

        out: dict[str, float] = {t: SIDE_GROSS / n for t in longs}
        for t in shorts:
            out[t] = -SIDE_GROSS / n
        return out
