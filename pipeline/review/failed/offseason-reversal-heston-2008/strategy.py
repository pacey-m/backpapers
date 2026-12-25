"""Off-season return reversal in S&P 500 stocks (months 13 to 23).

Paper: Heston, S. and Sadka, R. (2008), "Seasonality in the cross-section of
stock returns", Journal of Financial Economics 87(2), 418-445.
doi:10.1016/j.jfineco.2007.02.003

Rules (meta.json "rules"):
1. Decide at the last session of each month t, using adjusted daily closes. The
   month-end price of a month is the last available close in that calendar month.
2. Eligible stocks are the S&P 500 members on the decision date that have a close
   on that date and a month-end close for every one of the months t-23 through
   t-12.
3. For each eligible stock, compute the 11 simple monthly returns for months
   t-22 through t-12 (month-end close of the month divided by the month-end close
   of the previous month, minus 1). Counted from the coming holding month t+1,
   these are lags 13 to 23; the annual lags 12 and 24 are left out.
4. The signal is the arithmetic mean of these 11 returns.
5. Rank eligible stocks by the signal. Let n be one tenth of the number of
   eligible stocks, rounded down. Buy the n stocks with the lowest signal and
   short the n stocks with the highest signal.
6. Each long position has weight +1/n and each short position -1/n, so the
   portfolio is 100% long and 100% short (gross exposure 2).
7. All other stocks have zero weight. Hold until the next month-end, then
   rebalance to the new target weights.

Implementation notes
* Month t is the calendar month of the decision date. Months are matched by
  calendar period, so a month with no close stays missing (no forward fill).
* The engine's one forced initial decision, shortly before the backtest starts,
  is not a month-end; its calendar month is still treated as month t.
* Ties in the signal are broken by ticker name (stable sort).
* If n is 0, nothing is held.
* lookback = 500 sessions reaches back to the month-end of t-23.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

OLDEST_LAG = 23   # first month-end needed: t-23
NEWEST_LAG = 12   # last month-end needed: t-12
FRACTION = 10     # one tenth of eligible stocks on each side


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        current = ctx.date.to_period("M")
        months = pd.period_range(
            start=current - OLDEST_LAG, end=current - NEWEST_LAG, freq="M"
        )
        month_end = prices.groupby(prices.index.to_period("M")).last().reindex(months)

        eligible = prices.iloc[-1].notna() & month_end.notna().all(axis=0)
        window = month_end.loc[:, eligible[eligible].index]

        # 12 month-end prices give the 11 returns for months t-22 to t-12.
        returns = (window / window.shift(1) - 1.0).iloc[1:]
        signal = returns.mean(axis=0).sort_index().sort_values(kind="stable")

        n = len(signal) // FRACTION
        if n == 0:
            return {}

        target = {str(ticker): 1.0 / n for ticker in signal.index[:n]}
        target.update({str(ticker): -1.0 / n for ticker in signal.index[-n:]})
        return target
