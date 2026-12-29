"""Betting against volatility in Latin American equity markets (country ETFs).

Paper: Balbuena, P. F. and Roquete, R. M. (2026), "Does the betting against beta
strategy work in Latin American equity markets? Evidence from Brazil, Chile,
Mexico, and Peru", Revista Contabilidade & Finanças. doi:10.1590/1808-057x20262676

Rules (meta.json "rules"):
1. Universe: four country equity ETFs, EWZ (Brazil), ECH (Chile), EWW (Mexico)
   and EPU (Peru), standing in for the stocks of the four markets studied.
2. At each month-end, take each ETF's last 13 month-end adjusted closes
   (including the current one), compute the 12 simple monthly returns, and take
   their sample standard deviation (the sample estimator is our choice).
3. Rank the four ETFs from lowest to highest volatility and split them into
   quartiles, which with four ETFs means one ETF each: the lowest-volatility ETF
   forms the long leg and the highest-volatility ETF the short leg.
4. Hold +100% of NAV in the lowest-volatility ETF and -100% in the
   highest-volatility ETF, with no beta or volatility scaling; the other two ETFs
   have zero weight. Rebalance to these weights every month-end.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. The decision date's close is the current month's value. (This also
  applies to the engine's forced initial decision, which is not a month-end.)
* If any ETF lacks 13 month-end closes, all weights are zero.
* Exact volatility ties are broken by ticker order in the universe list (the
  sort is stable): the earlier ticker ranks as less volatile.
* lookback = 300 sessions always spans at least 13 calendar months.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS = 13
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["EWZ", "ECH", "EWW", "EPU"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        window = month_end.iloc[-MONTH_ENDS:]
        if len(window) < MONTH_ENDS or window.isna().any().any():
            return target

        returns = window.iloc[1:] / window.iloc[:-1].to_numpy() - 1.0
        vol = returns.std(ddof=1)

        ranked = sorted(self.universe, key=lambda t: float(vol[t]))
        target[ranked[0]] = LEG_WEIGHT
        target[ranked[-1]] = -LEG_WEIGHT
        return target
