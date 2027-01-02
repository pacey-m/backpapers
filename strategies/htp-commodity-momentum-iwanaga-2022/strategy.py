"""High-to-price (HTP) commodity futures momentum.

Paper: Iwanaga, Y. and Sakemoto, R. (2022), "Commodity momentum decomposition",
Journal of Futures Markets. doi:10.1002/fut.22382

Rules (meta.json "rules"):
1. Universe: the front-contract futures for copper, WTI crude, Brent crude, RBOB
   gasoline, heating oil, natural gas, gold, silver, platinum, corn, soybeans,
   soybean meal, soybean oil, Chicago wheat, live cattle, feeder cattle, lean
   hogs, cotton, coffee, cocoa and sugar. These are the paper's markets that are
   available to us.
2. Decide on the last session of each month m, the month before the one in which
   the return is earned. Use each market's month-end prices (roll-adjusted
   series) for the 11 month-ends from m-11 to m-1. The price of the decision
   month m itself is skipped.
3. For each market, HTP = ln(H / P(m-11)), where H is the highest of those 11
   month-end prices and P(m-11) is the month-end price that starts the window.
   HTP is therefore zero or positive.
4. Rank all markets that have all 11 month-end prices by HTP and split them into
   terciles. Each outer tercile holds k = floor(N/3) markets, where N is the
   number of eligible markets (our choice for the rounding; 7 when all 21 are
   eligible).
5. Go long the k markets with the highest HTP at +1/k each and short the k with
   the lowest HTP at -1/k each, giving 100% long and 100% short. The middle
   tercile has zero weight. Markets tied in HTP across a tercile boundary share
   that tercile's remaining places equally (our choice).
6. Hold the weights for one month and rebalance to new equal weights at the next
   month-end decision. If fewer than 3 markets are eligible, hold nothing.

Implementation notes
* A month-end price is the last available price in that calendar month.
* A market is eligible if all 11 month-end prices exist, it has a price in month
  m, and the starting price is positive (needed for the logarithm).
* HTP values within 1e-12 of the k-th value count as tied with it. The long and
  short legs are built separately and then added per market.
* Weights are set on month-end decisions. The one exception is the engine's forced
  initial decision (not a month-end, nothing held yet): it forms the portfolio
  right away. Month m is skipped by the signal, so it uses the same 11 month-ends
  as the decision at that month's end would.
* lookback = 260 sessions (about 12 months) always contains the month-end m-11.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTH_ENDS = 11  # month-ends m-11 .. m-1
TERCILES = 3
TIE_TOL = 1e-12


def top_leg(values: np.ndarray, k: int) -> np.ndarray:
    """Weights (summing to 1) on the k highest values; a tie at the k-th place shares the remaining slots."""
    cutoff = np.sort(values)[-k]
    above = values > cutoff + TIE_TOL
    tied = np.abs(values - cutoff) <= TIE_TOL
    leg = np.where(above, 1.0 / k, 0.0)
    leg[tied] = (k - int(above.sum())) / (k * int(tied.sum()))
    return leg


class Strategy(BaseStrategy):
    universe = [
        "HG=F", "CL=F", "BZ=F", "RB=F", "HO=F", "NG=F", "GC=F", "SI=F", "PL=F",
        "ZC=F", "ZS=F", "ZM=F", "ZL=F", "ZW=F", "LE=F", "GF=F", "HE=F",
        "TT=F", "KT=F", "CJ=F", "YO=F",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not ctx.is_month_end and ctx.holdings:
            return None

        month = prices.index[-1].to_period("M")
        monthly = prices.groupby(prices.index.to_period("M")).last()
        window = monthly.reindex(pd.period_range(end=month - 1, periods=FORMATION_MONTH_ENDS, freq="M"))

        eligible = window.notna().all() & monthly.loc[month].notna() & (window.iloc[0] > 0.0)
        names = [t for t in self.universe if eligible[t]]
        if len(names) < TERCILES:
            return {}

        formation = window[names].to_numpy(dtype=float)
        htp = np.log(formation.max(axis=0) / formation[0])

        k = len(names) // TERCILES
        net = top_leg(htp, k) - top_leg(-htp, k)
        return {t: float(w) for t, w in zip(names, net)}
