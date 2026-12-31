"""Volatility-adjusted momentum with a trend filter on cross-asset futures.

Paper: Moss, A., Clare, A., Thomas, S. and Seaton, J. (2015), "Trend Following
and Momentum Strategies for Global REITs", Journal of Real Estate Portfolio
Management 21(1), 21-31. doi:10.1080/10835547.2015.12089969

Rules (meta.json "rules"):
1. The universe is the 35 futures markets listed in instruments, all ranked
   together in one pool (our choice; the paper ranks 15 country REIT indices).
   Prices are the back-adjusted front-contract series.
2. Decide once a month, on the last session of the month, using month-end
   closes. The portfolio is held until the next month-end decision.
3. For each market with 13 month-end closes available, compute the 12-month
   return (latest month-end close divided by the month-end close 12 months
   earlier, minus 1). Divide it by the realised volatility over the same period,
   taken as the sample standard deviation of the 12 monthly returns (our choice
   of estimator).
4. Rank the markets by this ratio from highest to lowest and select the top 3 as
   the winners, whatever the sign of their ratios.
5. For each winner, compare the latest month-end close with its 10-month simple
   moving average of month-end closes (the current one and the nine before it,
   our choice of window). If the close is strictly above the average, hold the
   market long with a notional weight of 1/3 of NAV.
6. If a winner is not above its average, its 1/3 slot stays in cash and is not
   given to another market. All other markets have zero weight. There are no
   short positions and no leverage.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window, and the decision date's close stands for the current month. (The
  engine's one forced initial decision is not a month-end; the latest close
  stands in for it there too.)
* A market is ranked only if all 13 month-end closes are present and positive
  (price ratios need positive prices) and its volatility is above zero.
* Ties are broken by the order of the instruments list.
* If fewer than 3 markets are eligible, each selected one still gets only 1/3.
* lookback = 300 sessions always contains the 13 month-ends needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
SMA_MONTHS = 10
TOP_N = 3
SLOT = 1.0 / TOP_N


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        window = month_end.iloc[-(MOMENTUM_MONTHS + 1):]
        target = {ticker: 0.0 for ticker in self.universe}
        if len(window) < MOMENTUM_MONTHS + 1:
            return target

        scores: dict[str, float] = {}
        for ticker in self.universe:
            if ticker not in window.columns:
                continue
            closes = window[ticker]
            if closes.isna().any() or (closes <= 0.0).any():
                continue
            monthly = (closes / closes.shift(1) - 1.0).iloc[1:]
            vol = float(monthly.std(ddof=1))
            if not np.isfinite(vol) or vol <= 0.0:
                continue
            momentum = float(closes.iloc[-1] / closes.iloc[0] - 1.0)
            scores[ticker] = momentum / vol

        # sorted() is stable, so tied scores keep the instruments-list order.
        winners = sorted(scores, key=lambda t: scores[t], reverse=True)[:TOP_N]

        for ticker in winners:
            closes = window[ticker]
            average = float(closes.iloc[-SMA_MONTHS:].mean())
            if float(closes.iloc[-1]) > average:
                target[ticker] = SLOT
        return target
