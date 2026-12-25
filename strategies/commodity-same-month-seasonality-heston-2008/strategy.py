"""Same-month seasonality in commodity futures.

Paper: Heston, S. and Sadka, R. (2008), "Seasonality in the cross-section of
stock returns", Journal of Financial Economics 87(2), 418-445.
doi:10.1016/j.jfineco.2007.02.003
(The paper studies US stocks; this applies its same-calendar-month signal to
commodity futures.)

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures listed in instruments, using the
   back-adjusted front-contract series.
2. Decide at the close of the last session of each month t. The coming month
   is t+1.
3. For each market, take the month-end close (the last available close in each
   calendar month) from the price history up to the decision date.
4. Compute two monthly returns for the same calendar month as t+1: the return
   of month t-11 (month-end close of t-11 divided by that of t-12, minus 1) and
   the return of month t-23 (month-end close of t-23 divided by that of t-24,
   minus 1).
5. The signal is the simple average of these two returns. A market is eligible
   only if it has all four month-end closes and a price in month t.
6. If fewer than 6 markets are eligible, hold no positions.
7. Rank the eligible markets by the signal. With N eligible markets, let
   k = floor(N / 3).
8. Go long the k markets with the highest signal, each with weight +0.5 / k,
   and short the k markets with the lowest signal, each with weight -0.5 / k.
   All other markets have weight 0.
9. Gross notional exposure is therefore 100% of NAV (50% long, 50% short).
   Hold until the next month-end, then recompute.

Implementation notes
* The decision date's calendar month is month t (this also covers the engine's
  forced first decision, which is not a month-end).
* Months are looked up by calendar period, not by row position, so a month with
  no data does not shift the lags and is never forward-filled.
* Ties in the signal are broken alphabetically by ticker: tickers are ordered
  by name, then stably sorted from the highest signal to the lowest.
* A market whose signal is not finite (a zero month-end close) is not eligible.
* lookback = 560 sessions covers the 25 month-ends from t-24 to t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ANNUAL_LAGS = (11, 23)  # months t-11 and t-23: same calendar month as t+1
MIN_ELIGIBLE = 6
LEG_GROSS = 0.5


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
        flat = {ticker: 0.0 for ticker in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        current = ctx.date.to_period("M")
        needed = [current]
        for lag in ANNUAL_LAGS:
            needed += [current - lag, current - lag - 1]
        closes = month_end.reindex(needed)

        returns = [
            closes.loc[current - lag] / closes.loc[current - lag - 1] - 1.0
            for lag in ANNUAL_LAGS
        ]
        signal = sum(returns) / len(returns)
        eligible = signal[closes.notna().all() & np.isfinite(signal)]

        count = len(eligible)
        if count < MIN_ELIGIBLE:
            return flat

        ranked = eligible.sort_index().sort_values(ascending=False, kind="stable")
        k = count // 3
        weight = LEG_GROSS / k

        target = dict(flat)
        for ticker in ranked.index[:k]:
            target[ticker] = weight
        for ticker in ranked.index[-k:]:
            target[ticker] = -weight
        return target
