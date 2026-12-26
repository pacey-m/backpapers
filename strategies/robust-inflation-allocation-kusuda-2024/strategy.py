"""Robust stock, Treasury and TIPS timing on rate and inflation states.

Paper: Kusuda, K. and Kikuchi, K. (2024), "A Linear Approximate Robust Strategic
Asset Allocation with Inflation-Deflation Hedging Demand", Research Square.
doi:10.21203/rs.3.rs-3012011/v2

Rules (meta.json "rules"):
1. Decide at each month-end. The traded assets are SPY, IEF and TIP. Use only
   data up to and including the decision date. Forward-fill missing values of
   ^TNX and ^IRX.
2. State variable 1 on day t is the ^TNX close (10-year Treasury yield, in
   percent).
3. State variable 2 (inflation-deflation indicator) on day t is
   log(TIP_t / IEF_t) minus the average of log(TIP / IEF) over the 126 sessions
   ending on day t.
4. For each asset and each past day t, the 21-session excess return is
   P_(t+21) / P_t - 1 minus (^IRX_t / 100) x 21 / 252.
5. For each asset, run an ordinary least squares regression with an intercept of
   the 21-session excess return on both state variables at day t. Use the most
   recent 504 days t for which the 21-session forward return is already known
   (t no later than 21 sessions before the decision date). The daily
   observations overlap. If fewer than 252 complete observations exist, hold no
   positions.
6. The expected 21-session excess return vector mu is each asset's fitted
   regression evaluated at the two state variables of the decision date.
7. The covariance matrix Sigma is 21 times the sample covariance of the three
   assets' daily simple returns over the 63 sessions ending on the decision date.
8. Weights are w = Sigma^-1 x mu / 8, where 8 is the sum of an assumed relative
   risk aversion of 4 and an assumed ambiguity aversion of 4. Weights may be
   positive or negative.
9. Clip each weight to the range -1 to +1. Then, if the sum of absolute weights
   exceeds 2, scale all weights down proportionally so that it equals 2.
10. The rest of the capital stays in cash. Hold the positions until the next
    month-end.

Implementation notes
* ^TNX and ^IRX are signal only and are never traded. Both are quoted in percent.
* They are forward-filled first; the data are then restricted to sessions where
  SPY, IEF and TIP all have prices. "Sessions" means rows of that data.
* The 126-session mean needs a full window.
* A regression observation is complete when both state variables, ^IRX and the
  forward returns of all three assets are present, so the three regressions
  share the same days.
* If a state variable is missing on the decision date, or the 63-session return
  window is incomplete, no positions are held.
* A singular Sigma is handled with a pseudo-inverse.
* lookback = 660 covers 125 rows of indicator warm-up, 504 observations and the
  21-session forward window, with a small margin.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["SPY", "IEF", "TIP"]
LONG_YIELD = "^TNX"
BILL_YIELD = "^IRX"
STATES = ["yield_10y", "inflation"]
INFLATION_WINDOW = 126
HORIZON = 21
SESSIONS_PER_YEAR = 252
MAX_OBS = 504
MIN_OBS = 252
COV_WINDOW = 63
RISK_AVERSION = 4.0
AMBIGUITY_AVERSION = 4.0
MAX_ABS_WEIGHT = 1.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "TIP", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        yields = prices[[LONG_YIELD, BILL_YIELD]].ffill()
        closes = prices[ASSETS].dropna()
        if len(closes) <= COV_WINDOW or closes.index[-1] != prices.index[-1]:
            return {}
        yields = yields.loc[closes.index]

        ratio = np.log(closes["TIP"] / closes["IEF"])
        states = pd.DataFrame(
            {
                STATES[0]: yields[LONG_YIELD],
                STATES[1]: ratio - ratio.rolling(INFLATION_WINDOW).mean(),
            }
        )
        current = states.iloc[-1].to_numpy(dtype=float)
        if not np.isfinite(current).all():
            return {}

        # Forward returns are NaN for the last HORIZON rows, so only known ones are used.
        forward = closes.shift(-HORIZON) / closes - 1.0
        cash = yields[BILL_YIELD] / 100.0 * HORIZON / SESSIONS_PER_YEAR
        excess = forward.sub(cash, axis=0)

        sample = pd.concat([states, excess], axis=1).dropna().iloc[-MAX_OBS:]
        if len(sample) < MIN_OBS:
            return {}

        design = np.column_stack([np.ones(len(sample)), sample[STATES].to_numpy(dtype=float)])
        coef = np.linalg.lstsq(design, sample[ASSETS].to_numpy(dtype=float), rcond=None)[0]
        mu = np.concatenate([[1.0], current]) @ coef

        daily = closes.pct_change().iloc[-COV_WINDOW:]
        if daily.isna().to_numpy().any():
            return {}
        sigma = HORIZON * daily.cov().to_numpy(dtype=float)

        try:
            raw = np.linalg.solve(sigma, mu)
        except np.linalg.LinAlgError:
            raw = np.linalg.pinv(sigma) @ mu
        raw = raw / (RISK_AVERSION + AMBIGUITY_AVERSION)
        if not np.isfinite(raw).all():
            return {}

        clipped = np.clip(raw, -MAX_ABS_WEIGHT, MAX_ABS_WEIGHT)
        gross = float(np.abs(clipped).sum())
        if gross > MAX_GROSS:
            clipped = clipped * (MAX_GROSS / gross)

        return {ticker: float(weight) for ticker, weight in zip(ASSETS, clipped)}
