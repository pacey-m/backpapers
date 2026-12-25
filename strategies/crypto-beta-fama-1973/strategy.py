"""Crypto beta sort: long high-beta coins, short low-beta coins.

Paper: Fama, E. F. and MacBeth, J. D. (1973), "Risk, Return, and Equilibrium:
Empirical Tests", Journal of Political Economy. doi:10.1086/260061

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD,
   TRX-USD, XMR-USD, DASH-USD, ETC-USD, ZEC-USD, DOGE-USD, BNB-USD and
   LINK-USD. Decisions are made at the last daily close (UTC) of each calendar
   month.
2. Take the last 181 daily closes up to and including the decision date, giving
   180 daily simple returns. A coin's return on a day exists only if it has a
   close both on that day and on the previous day; missing prices are not filled.
3. The market return on each of those days is the equal-weighted average of the
   returns of all coins in the universe that have a return that day.
4. A coin is eligible if it has a close on the decision date and at least 170 of
   the 180 daily returns.
5. For each eligible coin, beta is the covariance of its daily returns with the
   market returns divided by the variance of the market returns, both computed
   over the days on which the coin has a return.
6. If fewer than 9 coins are eligible, hold no positions.
7. Rank eligible coins by beta. Let k be the number of eligible coins divided by
   3, rounded down. Go long the k highest-beta coins and short the k lowest-beta
   coins.
8. Each long position has weight +0.5/k and each short position has weight
   -0.5/k, so the long side totals 50% of NAV, the short side 50% and gross
   exposure is 100%. All other coins have weight 0.
9. Positions are held until the next month-end decision.

Implementation notes
* The market average includes every coin with a return that day, whether or not
  the coin is eligible.
* Covariance and variance both use ddof=1 on the same days for each coin.
* Coins are ranked by beta from high to low, with ties in alphabetical order of
  ticker. Longs are the first k of that list and shorts the last k.
* A coin whose beta is not finite (zero market variance) is left out.
* If fewer than 181 rows are available, all weights are zero.
* The engine's forced initial decision need not be a month-end; the same
  calculation is applied to the closes up to that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_CLOSES = 181
MIN_RETURNS = 170
MIN_ELIGIBLE = 9
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "ETH-USD",
        "XRP-USD",
        "LTC-USD",
        "BCH-USD",
        "ADA-USD",
        "XLM-USD",
        "TRX-USD",
        "XMR-USD",
        "DASH-USD",
        "ETC-USD",
        "ZEC-USD",
        "DOGE-USD",
        "BNB-USD",
        "LINK-USD",
    ]
    rebalance = "M"
    lookback = WINDOW_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < WINDOW_CLOSES:
            return flat

        window = prices.iloc[-WINDOW_CLOSES:]
        # A return is NaN unless both closes exist: nothing is forward-filled.
        returns = (window / window.shift(1) - 1.0).iloc[1:]
        market = returns.mean(axis=1)

        last_close = window.iloc[-1]
        counts = returns.count()

        betas: dict[str, float] = {}
        for ticker in self.universe:
            if pd.isna(last_close[ticker]) or counts[ticker] < MIN_RETURNS:
                continue
            coin = returns[ticker].dropna()
            same_days = market.loc[coin.index]
            variance = float(same_days.var(ddof=1))
            if not variance > 0.0:
                continue
            beta = float(coin.cov(same_days, ddof=1)) / variance
            if np.isfinite(beta):
                betas[ticker] = beta

        if len(betas) < MIN_ELIGIBLE:
            return flat

        ranked = sorted(betas, key=lambda t: (-betas[t], t))
        k = len(ranked) // 3
        leg_weight = SIDE_GROSS / k

        target = dict(flat)
        for ticker in ranked[:k]:
            target[ticker] = leg_weight
        for ticker in ranked[-k:]:
            target[ticker] = -leg_weight
        return target
