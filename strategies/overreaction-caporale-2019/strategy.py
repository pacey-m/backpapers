"""Fading unusually large weekly moves across markets.

Paper: Caporale, G. M., Gil-Alana, L. A. and Plastun, A. (2019), "Long-term
price overreactions: are markets inefficient?", Journal of Economics and
Finance. doi:10.1007/s12197-018-9464-8

Rules (meta.json "rules"):
1. Each market has a fixed slot of 1/7 of NAV in notional exposure. The seven
   markets are ES=F, GC=F, CL=F, 6E=F, 6J=F, 6B=F and 6A=F.
2. Decide at the last session of each week. For each market, build weekly closes
   as the last available adjusted daily close of each calendar week, including
   the current week at the decision date.
3. Compute weekly simple returns from consecutive weekly closes. Let r be the
   return of the week just ended.
4. Compute the mean m and the sample standard deviation s (ddof = 1) of the 52
   weekly returns before the current week. The current week is excluded.
5. If r > m + 1.0 * s (positive overreaction), set that market's weight to -1/7
   (short) for the coming week.
6. If r < m - 1.0 * s (negative overreaction), set that market's weight to +1/7
   (long) for the coming week.
7. Otherwise set the weight to 0. Every position therefore lasts one week unless
   a new signal at the next weekly decision renews or reverses it.
8. A market with fewer than 52 earlier weekly returns gets weight 0. Slots
   without a signal are not redistributed to other markets, so gross exposure is
   between 0 and 1 and the portfolio is often largely uninvested.

Implementation notes
* A calendar week is a week ending Friday (W-FRI). Weeks without any close for
  a market are not counted. A market with no close at all in the current week
  gets weight 0.
* 53 weekly returns are needed (52 earlier ones plus the current one), that is
  54 weekly closes. lookback = 300 sessions (about 60 weeks) covers this.
* The engine's one forced initial decision is not necessarily a week-end; there
  the week to date stands in for the current week.
* The engine trades at the close of the session after the decision date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY_WEEKS = 52
THRESHOLD = 1.0
SLOT = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "GC=F", "CL=F", "6E=F", "6J=F", "6B=F", "6A=F"]
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices.groupby(prices.index.to_period("W-FRI")).last()
        target = {ticker: 0.0 for ticker in self.universe}

        for ticker in self.universe:
            closes = weekly[ticker]
            if pd.isna(closes.iloc[-1]):
                continue
            returns = closes.dropna().pct_change().dropna()
            if len(returns) < HISTORY_WEEKS + 1:
                continue

            current = float(returns.iloc[-1])
            history = returns.iloc[-(HISTORY_WEEKS + 1):-1]
            mean = float(history.mean())
            std = float(history.std(ddof=1))

            if current > mean + THRESHOLD * std:
                target[ticker] = -SLOT
            elif current < mean - THRESHOLD * std:
                target[ticker] = SLOT

        return target
