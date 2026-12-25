"""Weekly contrarian stock reversal.

Paper: Lehmann, B. N. (1990), "Fads, Martingales, and Market Efficiency",
The Quarterly Journal of Economics 105(1), 1-28. doi:10.2307/2937816

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each week.
2. For every stock that is an S&P 500 member on the decision date, compute its
   past-week return: the adjusted close on the decision date divided by the
   adjusted close on the last session of the previous week, minus 1. Leave out
   stocks missing either price.
3. If fewer than 100 stocks have a valid return, hold no positions.
4. Compute the equal-weighted average of the valid returns, and each stock's
   deviation from it (its return minus the average).
5. Give each stock a weight equal to minus its deviation divided by half the sum
   of the absolute deviations of all valid stocks. Stocks below the average are
   held long and stocks above it short, with position size proportional to the
   size of the deviation.
6. This makes the long side total 100% of NAV and the short side total 100% of
   NAV (gross exposure 200%, net zero). No per-stock cap is applied.
7. Orders execute at the next session's close. The positions are held until the
   following weekly rebalance, when the whole portfolio is reset to the new
   weights; stocks without a new weight are closed.

Implementation notes
* The previous week's last session is the latest row whose ISO (year, week)
  differs from that of the decision date, so holidays are handled (no fixed
  5-session lag). lookback = 10 sessions always reaches it.
* Missing prices are not forward-filled.
* If the sum of absolute deviations is zero, nothing is held.
* Weights are multiplied by 0.9999 so that floating-point rounding cannot breach
  the gross exposure limit of 2.
* Returning {} or omitting a ticker closes its position.
* The engine's one forced initial decision is not a week-end; the same
  definition applies there (latest close against the previous week's last close).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_STOCKS = 100
ROUNDING_SCALE = 0.9999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        iso = prices.index.isocalendar()
        earlier_week = (
            (iso["year"] != iso["year"].iloc[-1])
            | (iso["week"] != iso["week"].iloc[-1])
        ).to_numpy(dtype=bool)
        if not earlier_week.any():
            return {}

        previous_close = prices.loc[earlier_week].iloc[-1]
        returns = prices.iloc[-1] / previous_close - 1.0
        returns = returns[np.isfinite(returns)]
        if len(returns) < MIN_STOCKS:
            return {}

        deviation = returns - returns.mean()
        total_abs = float(deviation.abs().sum())
        if total_abs <= 0.0:
            return {}

        target = -deviation / (0.5 * total_abs) * ROUNDING_SCALE
        return {ticker: float(weight) for ticker, weight in target.items()}
