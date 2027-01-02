"""Country index same-calendar-month seasonality (long-short).

Paper: Keloharju, M., Linnainmaa, J. T. and Nyberg, P. M. (2016), "Return
Seasonalities", Journal of Finance 71(4), 1557-1590. doi:10.1111/jofi.12398

Rules (meta.json "rules"):
1. Universe: 15 country equity markets, each held through one US-listed ETF: EWO
   (Austria), EWK (Belgium), EWC (Canada), EDEN (Denmark), EWQ (France), EWG
   (Germany), EWI (Italy), EWJ (Japan), EWN (Netherlands), ENOR (Norway), EWP
   (Spain), EWD (Sweden), EWL (Switzerland), EWU (United Kingdom) and SPY
   (United States).
2. On the last session of each month, compute monthly returns from month-end
   adjusted closes for every ETF. A country is eligible only if it has at least
   60 monthly returns (five years) up to and including the month just ended.
3. Signal: subtract from each country's monthly return the equal-weighted
   average return of all countries with data in that month. For each eligible
   country, average these demeaned returns over the months with the same
   calendar month as the coming month, using all such months in the previous 20
   years that are available (the 20-year window is our choice for country
   indexes).
4. Rank eligible countries on the signal. Hold the three highest long at +1/3 of
   NAV each and the three lowest short at -1/3 of NAV each (equal weights are
   our choice), giving 100% long and 100% short. All other countries get zero
   weight.
5. Rebalance every month and hold for the following month (trades execute at the
   next session's close, our choice of timing). If fewer than six countries are
   eligible, hold only cash.

Implementation notes
* A month-end price is the last close of each calendar month. The first month in
  the data has no prior month-end, so it gives no return.
* The history is expanding (all past data); the signal itself uses at most the
  20 years before the year of the holding month.
* The engine's forced initial decision may fall mid-month. The unfinished month
  is then dropped, which gives the portfolio of the last month-end.
* Ties in the ranking are broken by the order of the instrument list.
* lookback = 1279 sessions is the span from January 2015 to the end of January
  2020, the first month-end with 60 monthly returns.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_RETURNS = 60
WINDOW_YEARS = 20
LEG_SIZE = 3
LEG_WEIGHT = 1.0 / LEG_SIZE


class Strategy(BaseStrategy):
    universe = [
        "EWO", "EWK", "EWC", "EDEN", "EWQ", "EWG", "EWI", "EWJ",
        "EWN", "ENOR", "EWP", "EWD", "EWL", "EWU", "SPY",
    ]
    rebalance = "M"
    lookback = 1279
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]
        if len(month_end) <= MIN_RETURNS:
            return {}

        returns = month_end.pct_change().iloc[1:]
        coming = month_end.index[-1] + 1
        demeaned = returns.sub(returns.mean(axis=1), axis=0)
        same_month = (returns.index.month == coming.month) & (returns.index.year >= coming.year - WINDOW_YEARS)
        signal = demeaned.loc[same_month].mean()

        counts = returns.count()
        eligible = [t for t in self.universe if counts[t] >= MIN_RETURNS and pd.notna(signal[t])]
        if len(eligible) < 2 * LEG_SIZE:
            return {}

        # A stable sort keeps the instrument-list order among equal signals.
        ranked = signal[eligible].sort_values(ascending=False, kind="stable").index
        target = {t: LEG_WEIGHT for t in ranked[:LEG_SIZE]}
        target.update({t: -LEG_WEIGHT for t in ranked[-LEG_SIZE:]})
        return target
