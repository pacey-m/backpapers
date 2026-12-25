"""Same-calendar-month seasonality in stock returns.

Paper: Heston, S. and Sadka, R. (2008), "Seasonality in the cross-section of
stock returns", Journal of Financial Economics 87(2), 418-445.
doi:10.1016/j.jfineco.2007.02.003

Rules (meta.json "rules"):
1. Universe: on each decision date, the members of the S&P 500 on that date.
2. Decide on the last session of each month t. Take each stock's month-end
   adjusted close as the last available close in each calendar month.
3. Let m be the calendar month that follows month t (the holding month). For
   each stock, compute R1, its simple return over calendar month m one year
   earlier: the month-end close of that month divided by the month-end close of
   the month before it, minus 1. In month-end terms, with the current month-end
   as index 0, this is P(-11) / P(-12) - 1.
4. Compute R2 the same way for month m two years earlier: P(-23) / P(-24) - 1.
5. The signal is the average of R1 and R2. If R2 cannot be computed (no price
   that far back), the signal is R1 alone. Stocks without R1, or without a price
   on the decision date, are excluded.
6. Rank the eligible stocks by the signal. Let n be the number of eligible
   stocks divided by 10, rounded down.
7. Go long the n stocks with the highest signal at +1/n each (total +100% of
   NAV) and short the n stocks with the lowest signal at -1/n each (total -100%
   of NAV). All other stocks get zero weight.
8. Hold until the next month-end, then recompute. If fewer than 50 stocks are
   eligible, hold no positions.

Implementation notes
* Month-end closes are the last non-missing close of each calendar month in the
  window. Months are looked up by calendar period and never forward-filled, so
  a month without data makes the return that needs it missing.
* lookback = 506 sessions: 24 calendar months hold at most 505 NYSE sessions,
  so the window always reaches the month-end P(-24) once the data goes back
  that far. A shorter window would silently drop R2.
* The engine's forced initial decision (late December 2017) is not a month-end;
  there the latest close stands in for P(0). R2 is unavailable then.
* Ties in the signal are broken by ticker. Both legs come from one ordering, so
  they never overlap.
* Each leg is scaled by (1 - 1e-9) so that floating-point error cannot push
  gross exposure above 2.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_ELIGIBLE = 50
BUCKETS = 10
LEG_GROSS = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 506

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current = prices.index[-1].to_period("M")
        # Rows are P(-11), P(-12), P(-23), P(-24); absent months become NaN.
        past = month_end.reindex([current - 11, current - 12, current - 23, current - 24])

        r1 = past.iloc[0] / past.iloc[1] - 1.0
        r2 = past.iloc[2] / past.iloc[3] - 1.0
        signal = r1.where(r2.isna(), (r1 + r2) / 2.0)
        signal = signal[prices.iloc[-1].notna()].dropna()

        if len(signal) < MIN_ELIGIBLE:
            return {}

        n = len(signal) // BUCKETS
        ranked = signal.sort_index().sort_values(ascending=False, kind="stable")
        size = LEG_GROSS / n

        target = {ticker: size for ticker in ranked.index[:n]}
        target.update({ticker: -size for ticker in ranked.index[-n:]})
        return target
