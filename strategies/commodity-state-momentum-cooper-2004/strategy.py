"""Market-state momentum in commodity futures.

Paper: Cooper, M. J., Gutierrez, R. C. and Hameed, A. (2004), "Market States and
Momentum", The Journal of Finance. doi:10.1111/j.1540-6261.2004.00665.x
(The paper studies US stocks; this applies the idea to commodity futures.)

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures listed in instruments, using the
   front-contract back-adjusted daily closes. Decisions are made at the close of
   the last session of each month.
2. The month-end price of each market is its last available close in that
   calendar month. All returns are ratios of month-end prices.
3. Market state: for each of the last 24 months, take the equal-weighted average
   of the one-month returns of all markets that have a price at both the start
   and end month-end of that month. Compound these 24 basket returns.
4. If the compounded 24-month basket return is zero or positive, the state is UP.
   If it is negative, the state is DOWN.
5. In the DOWN state, set every weight to zero until a later month-end shows an
   UP state.
6. In the UP state, compute each market's six-month return: the current month-end
   price divided by the month-end price six months earlier, minus 1. No month is
   skipped. Only markets with both prices are eligible.
7. Rank the eligible markets by this return. With n eligible markets, let k be n
   divided by 3, rounded down (7 when all 23 are available). Go long the k
   highest and short the k lowest.
8. Each long position has weight +1/k and each short position -1/k, so the long
   side is 100% of NAV, the short side 100% and gross exposure 200%. All other
   markets have zero weight.
9. If fewer than 6 markets are eligible, or fewer than 24 monthly basket returns
   are available, hold nothing.
10. Positions are held for one month and then recomputed. The strategy is
    expected to be flat during long commodity bear markets.

Implementation notes
* Month-end prices are the last valid close of each calendar month, with no
  forward-filling across months. Non-positive closes are treated as missing.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end price.
* Ranking ties are broken by instrument order (the earlier one ranks higher).
* Weights are multiplied by a factor just below 1 so that floating-point
  rounding cannot push gross exposure above 2.
* lookback = 560 sessions (about 26 months) covers the 25 month-ends needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

STATE_MONTHS = 24
FORMATION_MONTHS = 6
MIN_ELIGIBLE = 6
FRACTION_DIVISOR = 3
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        closes = prices.reindex(columns=self.universe)
        closes = closes.where(closes > 0)
        month_end = closes.groupby(closes.index.to_period("M")).last()
        if len(month_end) < STATE_MONTHS + 1:
            return flat

        monthly = month_end / month_end.shift(1) - 1.0
        basket = monthly.mean(axis=1).iloc[-STATE_MONTHS:]
        if int(basket.count()) < STATE_MONTHS:
            return flat
        if float((1.0 + basket).prod()) - 1.0 < 0.0:
            return flat

        formation = month_end.iloc[-1] / month_end.iloc[-1 - FORMATION_MONTHS] - 1.0
        eligible = formation.dropna()
        n = len(eligible)
        if n < MIN_ELIGIBLE:
            return flat

        k = n // FRACTION_DIVISOR
        ranked = eligible.sort_values(ascending=False, kind="stable")
        size = ROUNDING_GUARD / k

        result = dict(flat)
        for ticker in ranked.index[:k]:
            result[ticker] = size
        for ticker in ranked.index[-k:]:
            result[ticker] = -size
        return result
