"""ESG fund returns as a weekly lead signal for conventional equities.

Paper: Andersson, E., Hoque, M., Rahman, M. L., Uddin, G. S. and Jayasekera, R.
(2022), "ESG investment: What do we learn from its interaction with stock,
currency and commodity markets?", International Journal of Finance & Economics.
doi:10.1002/ijfe.2341

Rules (meta.json "rules"):
1. On the last session of each week, take the last adjusted close of every
   calendar week (ending Friday) up to and including the decision date for SPY,
   EFA, EEM and SUSA, and compute simple weekly returns from those closes.
2. For each of SPY, EFA and EEM separately, fit an ordinary least squares
   regression with an intercept over the latest 104 weekly observations: the
   ETF's return in week t is explained by its own return in week t-1 and SUSA's
   return in week t-1.
3. Forecast the ETF's return for the coming week by applying the fitted
   coefficients to its own return and SUSA's return of the week that has just
   ended.
4. If the forecast is above zero, set the ETF's weight to +1/3. If it is below
   zero, set it to -1/3. If it is exactly zero, set it to 0.
5. SUSA is used only as a signal and always has weight 0.
6. If fewer than 104 complete regression observations are available for an ETF,
   give that ETF a weight of 0.
7. Gross exposure is at most 100% of NAV; net exposure can range from -100% to
   +100%. Positions are held until the next weekly decision.

Implementation notes
* Weekly closes are the last close in each week ending Friday. Weeks without
  sessions are dropped, and the four series are kept on common weeks only.
* The engine's one forced initial decision, two sessions before OOS_START, need
  not be the last session of its week. There the week to date is treated as the
  week that has just ended.
* 104 observations need 106 weekly closes, at most 530 sessions, so
  lookback = 560 is enough.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["SPY", "EFA", "EEM"]
SIGNAL = "SUSA"
WINDOW = 104
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "SUSA"]
    rebalance = "W"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices[self.universe].resample("W-FRI").last().dropna()
        returns = weekly.pct_change().dropna()
        signal_lag = returns[SIGNAL].shift(1)

        target = {ticker: 0.0 for ticker in self.universe}
        for ticker in TRADED:
            sample = pd.DataFrame(
                {
                    "y": returns[ticker],
                    "own_lag": returns[ticker].shift(1),
                    "signal_lag": signal_lag,
                }
            ).dropna()
            if len(sample) < WINDOW:
                continue
            sample = sample.iloc[-WINDOW:]

            design = np.column_stack(
                [
                    np.ones(WINDOW),
                    sample["own_lag"].to_numpy(),
                    sample["signal_lag"].to_numpy(),
                ]
            )
            coef = np.linalg.lstsq(design, sample["y"].to_numpy(), rcond=None)[0]
            latest = np.array(
                [1.0, returns[ticker].iloc[-1], returns[SIGNAL].iloc[-1]]
            )
            forecast = float(latest @ coef)

            if forecast > 0.0:
                target[ticker] = SLICE
            elif forecast < 0.0:
                target[ticker] = -SLICE
        return target
