"""Cross-sectional momentum in commodity futures.

Paper: Erb, C. B. and Harvey, C. R. (2006), "The Strategic and Tactical Value of
Commodity Futures", Financial Analysts Journal 62(2), 69-97.
doi:10.2469/faj.v62.n2.4084

Rules (meta.json "rules"):
1. Universe: the front-contract, back-adjusted series of the 23 commodity futures
   listed in the instruments. Rebalance on the last session of each month.
2. For each future, take its month-end closes (the last available close of each
   calendar month, with the decision date as the current month-end). The signal is
   the current month-end close divided by the month-end close 12 months earlier,
   minus 1. No month is skipped.
3. A future is eligible only if it has a price on the decision date (or within the
   previous 5 sessions) and a month-end close 12 months earlier.
4. If fewer than 6 futures are eligible, hold no positions. Otherwise let N be the
   number eligible and K = floor(N / 3) (K = 7 when all 23 are eligible).
5. Rank the eligible futures by the signal. Go long the K highest and short the K
   lowest; break ties by the order of the instruments list.
6. Weights are notional exposure: each long gets +0.5 / K and each short gets
   -0.5 / K, so the long leg totals +50% of NAV, the short leg -50% and gross
   exposure is 100%. All other futures get zero.
7. Positions are held until the next month-end rebalance. There is no volatility
   scaling, stop-loss or other filter.

Implementation notes
* The 12-month-earlier value is the last non-missing close of the same calendar
  month one year before. A future whose base price is missing, zero or negative
  is not eligible (prices are used only through this ratio).
* The current price is forward-filled over at most 5 sessions.
* Ties: there is one ranking, highest signal first, with equal signals kept in
  instruments order. Longs are its first K names and shorts its last K, so the
  two legs never overlap.
* The engine's forced initial decision is not a month-end; there the latest close
  stands in for the current month-end close.
* lookback = 280 sessions always reaches the month-end 12 months earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
MAX_STALE_SESSIONS = 5
MIN_ELIGIBLE = 6
LEG_EXPOSURE = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        base_month = prices.index[-1].to_period("M") - FORMATION_MONTHS
        if base_month not in month_end.index:
            return target

        current = prices.ffill(limit=MAX_STALE_SESSIONS).iloc[-1]
        base = month_end.loc[base_month]
        signal = current / base.where(base > 0.0) - 1.0

        # Listed in instruments order; sorted() is stable, so ties keep that order.
        eligible = [t for t in self.universe if pd.notna(signal[t])]
        if len(eligible) < MIN_ELIGIBLE:
            return target
        ranked = sorted(eligible, key=lambda t: -float(signal[t]))

        k = len(ranked) // 3
        for ticker in ranked[:k]:
            target[ticker] = LEG_EXPOSURE / k
        for ticker in ranked[-k:]:
            target[ticker] = -LEG_EXPOSURE / k
        return target
