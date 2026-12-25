"""Momentum in high-uncertainty stocks.

Paper: Zhang, F. (2006), "Information Uncertainty and Stock Returns", The
Journal of Finance. doi:10.2139/ssrn.535783

Rules (meta.json "rules"):
1. Decide on the last session of each month. The universe is the S&P 500 members
   on that date; SPY is never held (weight 0).
2. Weekly closes are the adjusted close on the last session of each calendar
   week, with the decision date's close ending the latest week. Take the last 53
   weekly closes, giving 52 weekly returns.
3. Uncertainty measure: for each stock, the standard deviation of its 52 weekly
   returns minus SPY's return in the same week.
4. Momentum signal: with month-end closes and t the current month-end, the
   return from the close at month-end t-12 to the close at month-end t-1
   (11 months, skipping the most recent month).
5. A stock is eligible only if it has a close on the decision date, all 53
   weekly closes and both momentum month-end closes.
6. Rank eligible stocks by the uncertainty measure and keep the top fifth (the
   most volatile; the number kept is the eligible count divided by 5, rounded
   down).
7. Within that group, rank by the momentum signal. Go long the top fifth
   (winners) and short the bottom fifth (losers), each count being the group size
   divided by 5, rounded down. Break ties by ticker name.
8. Equal-weight each side: the long weights sum to +100% of NAV and the short
   weights to -100% (gross exposure 200%, dollar neutral). All other stocks get
   zero weight.
9. Hold until the next month-end, then recompute and rebalance. If fewer than
   100 stocks are eligible, hold no positions.

Implementation notes
* A week's or month's close is the row of its last session in the window. Missing
  values are not filled from earlier sessions.
* The standard deviation is the sample standard deviation (ddof = 1).
* The engine's one forced initial decision is not a month-end; there the
  decision date's close stands in for month-end t.
* Ties are broken in ticker-name order, both in the volatility ranking and in the
  momentum ranking (winners are taken from the head of one descending momentum
  ranking and losers from its tail).
* Each side is scaled a hair under 100% so that floating-point rounding cannot
  push gross exposure above the 200% limit.
* lookback = 270 sessions covers both the 53 weekly closes and the 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WEEKLY_CLOSES = 53
FORMATION_MONTHS = 12
SKIP_MONTHS = 1
FRACTION = 5
MIN_ELIGIBLE = 100
SIDE_GROSS = 1.0 - 1e-9


def period_closes(prices: pd.DataFrame, freq: str) -> pd.DataFrame:
    """Rows of the last session of each calendar period ("W" or "M")."""
    periods = prices.index.to_period(freq)
    return prices.loc[~periods.duplicated(keep="last")]


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 270

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = period_closes(prices, "W")
        monthly = period_closes(prices, "M")
        if len(weekly) < WEEKLY_CLOSES or len(monthly) < FORMATION_MONTHS + 1:
            return {}

        weekly = weekly.iloc[-WEEKLY_CLOSES:]
        start = monthly.iloc[-(FORMATION_MONTHS + 1)]
        end = monthly.iloc[-(SKIP_MONTHS + 1)]

        stocks = sorted(t for t in prices.columns if t != MARKET)
        complete = (
            weekly[stocks].notna().all(axis=0)
            & prices[stocks].iloc[-1].notna()
            & start[stocks].notna()
            & end[stocks].notna()
        )
        eligible = [t for t in stocks if complete[t]]
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        closes = weekly[eligible]
        returns = (closes / closes.shift(1) - 1.0).iloc[1:]
        market = (weekly[MARKET] / weekly[MARKET].shift(1) - 1.0).iloc[1:]
        uncertainty = returns.sub(market, axis=0).std()

        group_size = len(eligible) // FRACTION
        ranked_vol = uncertainty.loc[eligible].sort_values(ascending=False, kind="mergesort")
        group = sorted(ranked_vol.index[:group_size])

        momentum = end[group] / start[group] - 1.0
        ranked_mom = momentum.sort_values(ascending=False, kind="mergesort")
        side_size = len(group) // FRACTION
        winners = ranked_mom.index[:side_size]
        losers = ranked_mom.index[-side_size:]

        weight = SIDE_GROSS / side_size
        target = {t: float(weight) for t in winners}
        target.update({t: float(-weight) for t in losers})
        return target
