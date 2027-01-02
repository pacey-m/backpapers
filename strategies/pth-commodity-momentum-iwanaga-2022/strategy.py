"""Price-to-high commodity futures momentum.

Paper: Iwanaga, Y. and Sakemoto, R. (2022), "Commodity momentum decomposition",
Journal of Futures Markets. doi:10.1002/fut.22382

Rules (meta.json "rules"):
1. Universe: 21 commodity futures (CL, BZ, NG, RB, HO, GC, SI, HG, PL, ZC, ZS,
   ZM, ZL, ZW, LE, GF, HE, KT, YO, CJ, TT), each the front contract. Prices are
   the back-adjusted closes, because unadjusted contract prices are not
   available.
2. Decide on the last session of each calendar month m. A month-end price is the
   close on the last session of a calendar month.
3. The formation window is the 11 month-end prices from month m-11 to month m-1.
   The decision month m is skipped, so its prices do not enter the signal.
4. For each market, take the highest of those 11 month-end prices. Daily prices
   between month-ends are not used.
5. Signal: PTH = natural log of (month-end price of month m-1 divided by that
   highest month-end price). It is zero or negative, and a value nearer zero
   ranks higher.
6. A market is eligible only if it has a positive month-end price in every one of
   the 11 formation months and a price on the decision date. Markets that are not
   eligible get zero weight.
7. Rank the eligible markets on PTH and split them into terciles of size
   k = floor(n / 3), where n is the number of eligible markets. The top k
   (highest PTH) are the long group and the bottom k (lowest PTH) the short
   group. Ties, including several markets at exactly zero, are broken by ticker
   in alphabetical order.
8. Equal weights within each leg: +1/k for each long and -1/k for each short,
   giving 100% long and 100% short notional. All other markets have zero weight.
9. Hold these target weights for one month, until the next month-end decision.

Implementation notes
* A month-end price is the last available close of the calendar month. A month
  with no data stays missing (nothing is carried forward from earlier months).
* Tie-break: markets are sorted once by (PTH descending, ticker ascending). The
  first k are long and the last k short, so among markets tied at the bottom the
  alphabetically later ones are shorted.
* The decision month is the month of ctx.date. On the engine's forced first
  decision, which is not a month-end, that unfinished month is the one skipped.
* With fewer than 3 eligible markets (k = 0) everything is in cash.
* lookback = 260 sessions (about 12 months) reaches back past the month-end of
  month m-11.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 11
GROUPS = 3


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZM=F", "ZL=F", "ZW=F",
        "LE=F", "GF=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        month = ctx.date.to_period("M")
        # Months m-11 to m-1; a month absent from the window becomes a row of NaN.
        formation = month_end.reindex(
            pd.period_range(end=month - 1, periods=FORMATION_MONTHS, freq="M")
        )
        latest = prices.iloc[-1]

        pth: dict[str, float] = {}
        for ticker in self.universe:
            closes = formation[ticker]
            # NaN > 0 is False, so a missing month also makes the market ineligible.
            if not bool((closes > 0.0).all()) or pd.isna(latest[ticker]):
                continue
            pth[ticker] = math.log(float(closes.iloc[-1]) / float(closes.max()))

        target = {ticker: 0.0 for ticker in self.universe}
        k = len(pth) // GROUPS
        if k == 0:
            return target

        ranked = sorted(pth, key=lambda ticker: (-pth[ticker], ticker))
        for ticker in ranked[:k]:
            target[ticker] = 1.0 / k
        for ticker in ranked[-k:]:
            target[ticker] = -1.0 / k
        return target
