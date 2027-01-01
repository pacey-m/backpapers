"""Commodity futures momentum quintile long-short.

Paper: Fuertes, A.-M., Miffre, J. and Fernández-Pérez, A. (2015), "Commodity
Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility",
Journal of Futures Markets 35(3), 274-297. doi:10.1002/fut.21656

Rules (meta.json "rules"):
1. Universe: 21 commodity futures (CL, NG, RB, HO, GC, SI, HG, PL, PA, ZC, ZS,
   ZW, ZM, ZL, LE, HE, GF, KT, YO, CJ, TT), each using the back-adjusted daily
   returns of its front contract. Decisions are made at the last session of each
   month.
2. For each ranking period R of 1, 3, 6 and 12 months, measure each commodity's
   past performance as its compounded return (our choice of compounding) from the
   month-end close R months earlier to the current month-end close. A commodity
   is ranked for a given R only if it has prices over the whole window (our
   choice).
3. For each R, sort the ranked commodities by past performance. The long side is
   the top 20% (best performers) and the short side is the bottom 20% (worst
   performers). The number per side is 20% of the ranked commodities rounded to
   the nearest integer, which is 4 when all 21 are available (our choice of
   rounding).
4. Within each R portfolio, weight the commodities of a side equally. The
   portfolio is fully collateralised, so the long side totals +50% of capital and
   the short side totals -50%. All other commodities get zero.
5. The final weights are the equal-weighted average of the four R portfolios (25%
   each), netting opposite positions in the same commodity.
6. Hold the positions for one month, then form the portfolios again at the next
   month-end.

Implementation notes
* A month-end close is the close on the last row of each calendar month in the
  window; the decision date's row is the current one. The engine's forced initial
  decision is not a month-end, so there the latest close stands in for it.
* The compounded return over R months is the ratio of the two back-adjusted
  closes minus 1.
* "Prices over the whole window" means no missing daily close from the month-end
  R months earlier through the decision date.
* Ties in past performance are broken by ticker (alphabetical order ranks first).
* An R with no commodity to select contributes nothing; the other R portfolios
  keep their 25% share.
* Netted weights are rounded to 12 decimals to remove floating-point residue.
* lookback = 300 sessions (about 14 months) covers the 12-month ranking period.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RANKING_MONTHS = (1, 3, 6, 12)
SIDE_FRACTION = 0.20
SIDE_EXPOSURE = 0.50


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_ends = prices.groupby(prices.index.to_period("M")).tail(1).index
        portfolio_share = 1.0 / len(RANKING_MONTHS)
        total = {t: 0.0 for t in self.universe}

        for months in RANKING_MONTHS:
            if len(month_ends) <= months:
                continue
            window = prices.loc[month_ends[-1 - months]:]
            complete = window.notna().all()
            performance = (window.iloc[-1] / window.iloc[0] - 1.0)[complete].dropna()

            per_side = int(round(SIDE_FRACTION * len(performance)))
            if per_side == 0:
                continue
            ranked = sorted(performance.index, key=lambda t: (-performance[t], t))
            stake = portfolio_share * SIDE_EXPOSURE / per_side
            for ticker in ranked[:per_side]:
                total[ticker] += stake
            for ticker in ranked[-per_side:]:
                total[ticker] -= stake

        return {t: float(round(w, 12)) for t, w in total.items()}
