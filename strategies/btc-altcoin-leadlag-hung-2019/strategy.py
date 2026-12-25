"""Bitcoin lead-lag into altcoins.

Paper: Hung, N. T. (2019), "Return and volatility spillover across equity markets
between China and Southeast Asian countries", Journal of Economics, Finance and
Administrative Science. doi:10.1108/jefas-10-2018-0106
(The paper studies equity markets; applying it to crypto is our own extension.)

Rules (meta.json "rules"):
1. Use daily closes (UTC calendar days) of BTC-USD, ETH-USD, XRP-USD, LTC-USD and
   BCH-USD, and compute simple daily returns r[t] = P[t] / P[t-1] - 1.
2. Rebalance every day. For each altcoin i (ETH, XRP, LTC, BCH) separately,
   estimate by ordinary least squares the regression
   r_i[s] = a + b * r_i[s-2] + c * r_BTC[s-2] + error.
3. The estimation window is the 365 most recent observations s, ending at the
   decision day t. Only data up to and including day t is used.
4. The two-day lag matches execution: an order decided at the close of day t fills
   at the close of day t+1, so the position first earns the return of day t+2.
5. Forecast for coin i: f_i = a + b * r_i[t] + c * r_BTC[t].
6. If f_i > 0, set the weight of coin i to +0.25. If f_i < 0, set it to -0.25.
   If f_i is exactly 0, set it to 0.
7. A coin that does not yet have 365 complete observations, or has a missing price
   needed for today's forecast, gets weight 0. Its 0.25 slice is not given to the
   other coins.
8. BTC-USD always has weight 0. Gross exposure is at most 100% of NAV, net
   exposure is between -100% and +100%, and unused capital stays in cash.

Implementation notes
* Missing prices are not forward-filled: a return that needs a missing price is
  NaN. A "complete observation" is a day s on which r_i[s], r_i[s-2] and
  r_BTC[s-2] are all available. Incomplete days are dropped before the last 365
  observations are taken.
* lookback = 368 days: 365 observations, plus two days of predictor lag, plus one
  price for the first return.
* A full weight vector is returned every day (never "no change").
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "BTC-USD"
ALTCOINS = ["ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD"]
WINDOW = 365
LAG = 2
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD"]
    rebalance = "D"
    lookback = WINDOW + LAG + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices / prices.shift(1) - 1.0
        btc = returns[SIGNAL]
        target = {ticker: 0.0 for ticker in self.universe}

        for coin in ALTCOINS:
            own = returns[coin]
            today = np.array([1.0, own.iloc[-1], btc.iloc[-1]], dtype=float)
            if not np.isfinite(today).all():
                continue

            data = pd.DataFrame(
                {"y": own, "own_lag": own.shift(LAG), "btc_lag": btc.shift(LAG)}
            ).dropna()
            if len(data) < WINDOW:
                continue
            sample = data.iloc[-WINDOW:]

            design = np.column_stack(
                [
                    np.ones(WINDOW),
                    sample["own_lag"].to_numpy(dtype=float),
                    sample["btc_lag"].to_numpy(dtype=float),
                ]
            )
            observed = sample["y"].to_numpy(dtype=float)
            coefficients = np.linalg.lstsq(design, observed, rcond=None)[0]
            forecast = float(today @ coefficients)

            if forecast > 0.0:
                target[coin] = SLICE
            elif forecast < 0.0:
                target[coin] = -SLICE

        return target
