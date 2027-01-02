"""Commodity futures same-calendar-month seasonality (long-short).

Paper: Keloharju, M., Linnainmaa, J. T. and Nyberg, P. M. (2016), "Return
Seasonalities", The Journal of Finance. doi:10.1111/jofi.12398

Rules (meta.json "rules"):
1. Universe: the front-contract futures for 19 commodities (CL, BZ, NG, RB, HO,
   GC, SI, HG, ZC, ZS, ZW, KE, LE, HE, GF, KT, YO, CJ, TT). Use returns of the
   back-adjusted series, not price levels.
2. At the last session of each month, compute each commodity's monthly returns
   from month-end close to month-end close, using all complete months up to and
   including the month just ended. Portfolios are re-formed every month and the
   orders trade at the next session's close (our choice of timing).
3. Demean the returns across commodities: in every past month, subtract from each
   commodity's return the equal-weighted average return of all commodities that
   have a return in that month.
4. Signal: let m be the calendar month that is about to start. Each commodity's
   score is the average of its demeaned returns in calendar month m over the
   prior 20 years, using as many of those years as the data contain.
5. Only commodities with at least five years of history (at least 60 monthly
   returns) on the decision date are ranked.
6. Portfolio size: three commodities on the long side and three on the short side
   when 15 or more are eligible, two on each side when fewer than 15 are
   eligible. Stay in cash if fewer than 4 are eligible (our choice).
7. Go long the commodities with the highest scores and short those with the
   lowest, equal weighted within each side (our choice), with 100% of NAV
   notional long and 100% short (+1/3 and -1/3 each with three per side). All
   other commodities have zero weight. Hold for one month.

Implementation notes
* The month-end close is the last available close in each calendar month. A
  return needs the closes of two consecutive months, so the first month of data
  has none and nothing is filled across a missing month.
* The engine's forced initial decision may not fall on a month-end. The current
  month is then incomplete: it is left out and is the target month, which gives
  the portfolio formed at the previous month-end.
* A commodity also needs a price on the decision date and at least one
  observation in calendar month m to be eligible.
* Ties in the score are broken by the order of the instrument list.
* expanding = True so that every past month is available (the 20-year limit is
  applied in the code). lookback = 1300 sessions covers the 60 monthly returns
  that the first ranking needs.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SEASON_YEARS = 20
MIN_RETURNS = 60
MIN_ELIGIBLE = 4
LARGE_CROSS_SECTION = 15
SIDE_LARGE = 3
SIDE_SMALL = 2


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 1300
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe]
        monthly = closes.where(closes > 0.0).groupby(closes.index.to_period("M")).last()
        returns = monthly / monthly.shift(1) - 1.0

        current = closes.index[-1].to_period("M")
        last_complete = current if ctx.is_month_end else current - 1
        target = last_complete + 1

        returns = returns.loc[returns.index <= last_complete]
        demeaned = returns.sub(returns.mean(axis=1), axis=0)
        same_month = demeaned.loc[
            (demeaned.index.month == target.month)
            & (demeaned.index.year >= target.year - SEASON_YEARS)
            & (demeaned.index.year < target.year)
        ]
        score = same_month.mean()
        history = returns.count()
        today = closes.iloc[-1]

        weights = {t: 0.0 for t in self.universe}
        eligible = [
            t for t in self.universe
            if history[t] >= MIN_RETURNS and pd.notna(score[t]) and pd.notna(today[t])
        ]
        if len(eligible) < MIN_ELIGIBLE:
            return weights

        side = SIDE_LARGE if len(eligible) >= LARGE_CROSS_SECTION else SIDE_SMALL
        ranked = sorted(eligible, key=lambda t: -float(score[t]))  # stable: ties keep list order
        for t in ranked[:side]:
            weights[t] = 1.0 / side
        for t in ranked[-side:]:
            weights[t] = -1.0 / side
        return weights
