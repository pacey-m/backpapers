"""Monthly overreaction reversal across futures markets.

Paper: Caporale, G. M., Gil-Alana, L. A. and Plastun, A. (2019), "Long-term price
overreactions: are markets inefficient?", Journal of Economics and Finance.
doi:10.1007/s12197-018-9464-8

Rules (meta.json "rules"):
1. Markets: ES=F, GC=F, CL=F, 6E=F, 6J=F, 6B=F and 6A=F. Each has a fixed slice
   of 1/7 of NAV in notional exposure.
2. Decide on the last session of each month. For each market, take its month-end
   closes (the last available back-adjusted close in each calendar month, with the
   decision date as the current month-end) and compute simple monthly returns as
   close divided by the previous month-end close, minus 1.
3. Let r be the return of the month that ends on the decision date. Let m and s
   be the mean and the sample standard deviation (ddof = 1) of the 24 monthly
   returns before it, not including r.
4. If r > m + s (an unusually strong month), set the market's weight to -1/7
   (short).
5. If r < m - s (an unusually weak month), set the market's weight to +1/7 (long).
6. Otherwise set the market's weight to 0. Unused slices are not redistributed to
   other markets.
7. Positions are held until the next month-end, when every market is evaluated
   again from scratch. A market that triggers again in the same direction keeps
   its position.
8. A market with fewer than 24 prior monthly returns, a missing current return or
   s equal to 0 gets weight 0.

Implementation notes
* "Keeps its position" is read as no trade: a market already held in the signalled
  direction gets None, so its notional drifts and is not reset to 1/7.
* The 24 prior returns are those of the 24 calendar months before the current one.
  If any of them is missing, the market has fewer than 24 and gets weight 0.
* A return whose previous month-end close is zero or negative is treated as missing.
* The engine's one forced initial decision, before the backtest start, is not a
  month-end; there the latest close stands in for the current month-end close.
* lookback = 600 sessions covers the 26 month-end closes needed (25 returns).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

STAT_MONTHS = 24
THRESHOLD_STD = 1.0
SLICE = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "GC=F", "CL=F", "6E=F", "6J=F", "6B=F", "6A=F"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        previous = month_end.shift(1)
        returns = month_end / previous.where(previous > 0.0) - 1.0

        target: dict[str, float | None] = {}
        for ticker in self.universe:
            signal = self._signal(returns[ticker])
            if signal * ctx.holdings.get(ticker, 0.0) > 0.0:
                target[ticker] = None
            else:
                target[ticker] = signal * SLICE
        return target

    @staticmethod
    def _signal(returns: pd.Series) -> float:
        """-1.0 (short), +1.0 (long) or 0.0 for one market's monthly returns."""
        if len(returns) < STAT_MONTHS + 1:
            return 0.0
        current = returns.iloc[-1]
        history = returns.iloc[-(STAT_MONTHS + 1):-1].dropna()
        if pd.isna(current) or len(history) < STAT_MONTHS:
            return 0.0
        mean = float(history.mean())
        std = float(history.std(ddof=1))
        if not std > 0.0:
            return 0.0
        if current > mean + THRESHOLD_STD * std:
            return -1.0
        if current < mean - THRESHOLD_STD * std:
            return 1.0
        return 0.0
