"""One-day momentum in the largest cryptocurrencies.

Paper: Zaremba, A., Bilgin, M. H., Long, H., Mercik, A. R. and Szczygielski, J. J.
(2021), "Up or down? Short-term reversal, momentum, and liquidity effects in
cryptocurrency markets", International Review of Financial Analysis 78, 101908.
doi:10.1016/j.irfa.2021.101908

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD and LTC-USD. They stand in for the paper's liquid
   group, which is the 2% of coins with the lowest Amihud illiquidity ratio.
   Using a fixed list of three coins instead of that daily screen is our choice.
2. Once a day, at the UTC close (24:00, decision time "close"), compute for each
   coin the last day's log return: ln(close of the day just ending / close of the
   previous day), from daily UTC closes. Orders fill immediately afterwards.
3. Rank the three coins on that return. Buy the one with the highest return and
   short the one with the lowest; the middle coin has zero weight. The paper
   sorts its liquid group into fifths; taking one coin per side out of three is
   our choice.
4. This is the zero-investment high-minus-low portfolio with equal weighting
   inside each side: weight +1.0 (100% of NAV) on the long coin and -1.0 (100% of
   NAV short) on the short coin, so gross exposure is 2.
5. Hold for one day, then rank again at the next close and reset the weights to
   +1.0, -1.0 and 0. The portfolio is always invested. If any of the three coins
   lacks a close for the current or the previous day, set all weights to zero for
   that day (our choice).

Implementation notes
* One bar per day ("1Day"), so the last two rows are the day just ending and the
  previous day. The "close" decision fills one minute into the next day.
* A close is "lacking" if it is NaN, infinite or not positive, or if its daily bar
  is absent: the latest bar is a day or more older than the decision time, or the
  two latest bars are more than one day apart.
* The full target weights are returned at every decision, so both legs are reset
  each day.
* Exact ties are broken by universe order with a stable sort: among tied coins
  the earlier one ranks lower.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0
ONE_DAY = pd.Timedelta(days=1)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        if len(prices) < 2:
            return target
        previous_end, last_end = prices.index[-2], prices.index[-1]
        if ctx.time - last_end >= ONE_DAY or last_end - previous_end > ONE_DAY:
            return target

        closes = prices[self.universe].iloc[-2:].to_numpy(dtype=float)
        if not (np.isfinite(closes).all() and (closes > 0.0).all()):
            return target

        returns = np.log(closes[1] / closes[0])
        order = np.argsort(returns, kind="stable")
        target[self.universe[int(order[-1])]] = LONG_WEIGHT
        target[self.universe[int(order[0])]] = SHORT_WEIGHT
        return target
