"""Weekly contrarian stock reversal.

Paper: Lehmann, B. N. (1990), "Fads, Martingales, and Market Efficiency",
The Quarterly Journal of Economics 105(1), 1-28. doi:10.2307/2937816

Rules (meta.json "rules"):
1. Universe: on each decision date, all S&P 500 members on that date that have
   an adjusted close both on the decision date and at the start of the signal
   window. No other filter on price, size or liquidity.
2. Timing: a week runs from Wednesday to Tuesday. Decide once a week at the
   close of the last NYSE session before that week's Tuesday (normally Monday;
   the preceding Friday if Monday is a holiday). On every other day return no
   change.
3. Signal: each stock's return R_i over the first part of the week (Wednesday
   through Monday), from the close that ended the previous week (the previous
   Tuesday, or the last session before it if that Tuesday was a holiday) to the
   decision date's close. The Tuesday return is left out of the signal.
4. Weights: let Rbar be the equal-weighted average of R_i over all eligible
   stocks and d_i = R_i - Rbar. Each stock's weight is
   w_i = -d_i / (sum of all positive d_j). Stocks below the average are bought
   and stocks above it are shorted, giving 100% of NAV long and 100% short.
5. Holding: the trades execute at the next session's close (normally Tuesday)
   and are held for one week, until the next weekly rebalance executes. There
   are no stops, trend filters or volatility scaling.

Implementation notes
* The strategy is called daily and returns None except on decision days: every
  Monday session, and a Friday whose following Monday is a scheduled NYSE
  holiday. The holidays come from calendar rules, so no future data is used.
  Unscheduled closures are not anticipated.
* The start of the signal window is the last row dated on or before the Tuesday
  of the previous week. Prices are not forward-filled: a stock missing either
  end is left out.
* Stocks not selected are omitted from the result, which closes any earlier
  position in them.
* If fewer than two stocks are eligible, or no stock deviates from the average,
  nothing is held.
* Weights are multiplied by 0.999999 so that rounding cannot push gross
  exposure above 2.
* lookback = 10 sessions always reaches back to the previous Tuesday.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MONDAY = 0
TUESDAY = 1
FRIDAY = 4
JUNETEENTH_FROM = 2022
MIN_STOCKS = 2
MIN_DEVIATION = 1e-12
ROUNDING_BUFFER = 0.999999


def _is_monday_holiday(day: pd.Timestamp) -> bool:
    """Whether ``day``, a Monday, is a scheduled NYSE holiday."""
    month, dom = day.month, day.day
    if month == 1:
        # New Year's Day (or observed after a Sunday); Martin Luther King Jr. Day.
        return dom in (1, 2) or 15 <= dom <= 21
    if month == 2:
        return 15 <= dom <= 21  # Washington's Birthday
    if month == 5:
        return dom >= 25  # Memorial Day
    if month == 6:
        return day.year >= JUNETEENTH_FROM and dom in (19, 20)
    if month == 7:
        return dom in (4, 5)  # Independence Day
    if month == 9:
        return dom <= 7  # Labor Day
    if month == 12:
        return dom in (25, 26)  # Christmas
    return False


def _is_decision_day(day: pd.Timestamp) -> bool:
    """Whether the session ``day`` is the last one before its week's Tuesday."""
    if day.day_of_week == MONDAY:
        return True
    return day.day_of_week == FRIDAY and _is_monday_holiday(day + pd.Timedelta(days=3))


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = ctx.date.normalize()
        if not _is_decision_day(today):
            return None

        days_to_tuesday = (TUESDAY - today.day_of_week) % 7
        previous_tuesday = today + pd.Timedelta(days=days_to_tuesday - 7)
        earlier = prices.loc[prices.index.normalize() <= previous_tuesday]
        if earlier.empty:
            return {}

        returns = (prices.iloc[-1] / earlier.iloc[-1] - 1.0).astype(float)
        returns = returns.replace([math.inf, -math.inf], math.nan).dropna()
        if len(returns) < MIN_STOCKS:
            return {}

        deviation = returns - returns.mean()
        positive_sum = float(deviation[deviation > 0.0].sum())
        if not positive_sum > MIN_DEVIATION:
            return {}

        target = -deviation / positive_sum * ROUNDING_BUFFER
        return {ticker: float(weight) for ticker, weight in target.items()}
