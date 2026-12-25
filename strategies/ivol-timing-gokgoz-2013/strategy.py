"""Market timing with average idiosyncratic volatility.

Paper: Gökgöz, F. and Altıntaş, İ. (2013), "Does Idiosyncratic Volatility Matter
in the Emerging Markets? Istanbul Stock Exchange Evidence", Economic
Research-Ekonomska Istraživanja. doi:10.1080/1331677x.2013.11517626

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. Use the daily adjusted closes of
   the S&P 500 members on the decision date (SPY is not part of the signal
   calculation).
2. Compute daily simple returns for each member. On each day, the market return
   is the equal-weighted mean of the returns of all members with a valid return
   that day.
3. For each calendar month in the available history, and for each member with a
   valid return on every session of that month, sum over the month's sessions the
   squared difference between the stock's daily return and that day's market
   return. This is the stock's idiosyncratic variance for the month.
4. The month's average idiosyncratic variance is the equal-weighted mean of these
   values across the eligible stocks. Ignore months with fewer than 15 sessions
   of returns or fewer than 100 eligible stocks.
5. Take the most recent 24 monthly values, including the month ending on the
   decision date (use all available values if there are fewer than 24, but
   require at least 12; otherwise hold no position).
6. If the current month's value is strictly above the median of those values,
   set SPY to +100% of NAV. Otherwise set SPY to -100% of NAV.
7. All S&P 500 member stocks have zero weight. The position is held until the
   next month-end. The strategy is expected to be short about half of the time.

Implementation notes
* lookback = 500 sessions, about the most the index price history allows. That
  is slightly less than 24 full months, so the oldest month in the window is
  usually partial. It is used if it has at least 15 returns; otherwise only 23
  monthly values are available.
* Returns are not forward-filled across missing prices. A month's "sessions" are
  the return dates of that month present in the window.
* If the decision month itself does not qualify under rule 4, there is no current
  value, so no position is held.
* The engine's forced initial decision (just before the reporting start) is not a
  month-end; there the month to date stands in for the current month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
MIN_SESSIONS = 15
MIN_STOCKS = 100
MAX_MONTHS = 24
MIN_MONTHS = 12
EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        members = prices.drop(columns=TRADED, errors="ignore")
        returns = members.pct_change(fill_method=None).iloc[1:]
        if returns.empty:
            return {TRADED: 0.0}

        market = returns.mean(axis=1)
        squared = returns.sub(market, axis=0) ** 2
        months = returns.index.to_period("M")

        sessions = returns.groupby(months).size()
        eligible = returns.groupby(months).count().eq(sessions, axis=0)
        idio_var = squared.groupby(months).sum().where(eligible)

        valid = (sessions >= MIN_SESSIONS) & (eligible.sum(axis=1) >= MIN_STOCKS)
        average = idio_var.mean(axis=1)[valid].iloc[-MAX_MONTHS:]

        if len(average) < MIN_MONTHS or average.index[-1] != months[-1]:
            return {TRADED: 0.0}

        high = float(average.iloc[-1]) > float(average.median())
        return {TRADED: EXPOSURE if high else -EXPOSURE}
