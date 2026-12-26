"""Crypto one-month cross-sectional reversal.

Paper: Brown, R. and Wang, B. (2025), "Winners Revert, Losers Revert-Granularity
Matters", The Journal of Beta Investment Strategies. doi:10.3905/jbis.2025.1.102
(The paper studies individual stocks; meta.json records the assumptions made to
apply its reversal idea to cryptocurrencies.)

Rules (meta.json "rules"):
1. The universe is BTC-USD, ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD,
   XLM-USD, EOS-USD, TRX-USD, XMR-USD, DASH-USD and ETC-USD.
2. Decide on the last calendar day of each month, using daily UTC closes up to
   and including that day.
3. A coin is eligible if it has a positive close on the decision date and on the
   last day of the previous month, and its closes over the last 7 days
   (including the decision date) are not all identical. A missing close is not
   filled from an older one for this check.
4. For each eligible coin, the past one-month return is the close on the decision
   date divided by the close on the last day of the previous month, minus 1. No
   days are skipped.
5. Rank the eligible coins by this return. With N eligible coins, let k be N
   divided by 3, rounded down (4 when all 12 are eligible).
6. Buy the k coins with the lowest returns, each with weight +1/k (100% of NAV in
   total on the long side). Short the k coins with the highest returns, each with
   weight -1/k (100% of NAV in total on the short side).
7. All other coins get zero weight. If fewer than 6 coins are eligible, hold no
   positions.
8. Positions are held until the next month-end, when the ranking is repeated and
   weights are reset.

Implementation notes
* The engine calls this on the last calendar day of each month (24/7 calendar).
  On its one forced initial decision, which need not be a month-end, the latest
  close stands in for the month-end close; the base is still the last day of the
  previous calendar month.
* The previous month-end is the last row dated in the prior calendar month, and
  it must be that month's final calendar day. Otherwise no coin is eligible.
* In the 7-day staleness check, missing closes are ignored; a coin needs at least
  two different closes among those that exist.
* Ties in returns are broken by ticker name.
* A full set of target weights is returned every time, so dropped coins are
  closed. Between decisions the positions drift with prices.
* lookback = 40 days always reaches the last day of the previous month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

STALE_DAYS = 7
MIN_ELIGIBLE = 6
GROUPS = 3


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "ETH-USD",
        "XRP-USD",
        "LTC-USD",
        "BCH-USD",
        "ADA-USD",
        "XLM-USD",
        "EOS-USD",
        "TRX-USD",
        "XMR-USD",
        "DASH-USD",
        "ETC-USD",
    ]
    rebalance = "M"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        previous_month = ctx.date.to_period("M") - 1
        prior = prices[prices.index.to_period("M") == previous_month]
        if prior.empty or not prior.index[-1].is_month_end:
            return target

        close = prices.iloc[-1]
        base = prior.iloc[-1]
        recent = prices.iloc[-STALE_DAYS:]

        returns: dict[str, float] = {}
        for t in self.universe:
            # NaN fails both comparisons, so a missing close drops the coin.
            if not (close[t] > 0.0 and base[t] > 0.0):
                continue
            if recent[t].nunique() < 2:
                continue
            returns[t] = float(close[t] / base[t]) - 1.0

        if len(returns) < MIN_ELIGIBLE:
            return target

        ranked = sorted(returns, key=lambda t: (returns[t], t))
        k = len(ranked) // GROUPS
        for t in ranked[:k]:
            target[t] = 1.0 / k
        for t in ranked[-k:]:
            target[t] = -1.0 / k
        return target
