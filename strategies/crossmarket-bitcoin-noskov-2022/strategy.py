"""Bitcoin timing from lagged traditional-market returns.

Paper: Noskov, N. A. and Shilov, K. D. (2022), "Efficiency of the
Cryptocurrency Market After the COVID-19 Pandemic", Ekonomicheskaya Politika
(Economic Policy) 17(6), 140-165. doi:10.18288/1994-5124-2022-6-140-165

Rules (meta.json "rules"):
1. Trade a single instrument, GBTC, as a stand-in for Bitcoin priced in US
   dollars. Decide at every NYSE session close.
2. Compute daily log returns ln(P_t / P_(t-1)) from closing prices for GBTC
   (the variable to forecast) and for five factors: ^GSPC, ^VIX, ^OVX,
   DX-Y.NYB and 000001.SS. If a factor has no price on a session, carry its
   last price forward, so its return that day is zero.
3. The model is an OLS regression with an intercept. GBTC's return on session s
   is regressed on lags 1-5 of the S&P 500 return, lags 1-4 of the VIX return,
   lags 1-4 of the OVX return, lags 1-4 of the dollar index return and lags 1-3
   of the Shanghai Composite return (20 regressors). The lag counts stay fixed.
4. On each decision date t, re-estimate the coefficients on the 30 most recent
   observations (dependent returns on sessions t-29 to t with their own lagged
   factor returns).
5. Forecast GBTC's return for session t+1 with these coefficients and the factor
   returns observed up to and including t (lag 1 is the return on session t).
6. If the forecast is positive, set the GBTC weight to 1.0. If it is negative,
   set the weight to 0. If it is exactly zero, make no change.
7. Never sell short and never use leverage.

Implementation notes
* Lag k of a factor at row s is that factor's return at row s-k. The forecast
  row is the row after the last one, so its lag 1 is the return on session t.
* 30 observations plus 5 lags need 35 returns (36 prices). lookback = 60 leaves
  spare rows so that a factor's holiday closure at the start of the rows used
  can still be filled from an earlier price. With too few returns: cash.
* If any value in the training set or forecast row is NaN or infinite, the
  position is left unchanged.
* The signal series are never given a weight; only GBTC is traded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET = "GBTC"
FACTOR_LAGS = (
    ("^GSPC", 5),
    ("^VIX", 4),
    ("^OVX", 4),
    ("DX-Y.NYB", 4),
    ("000001.SS", 3),
)
WINDOW = 30
MAX_LAG = 5


class Strategy(BaseStrategy):
    universe = ["GBTC", "^GSPC", "^VIX", "^OVX", "DX-Y.NYB", "000001.SS"]
    rebalance = "D"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        factors = [name for name, _ in FACTOR_LAGS]
        levels = pd.concat([prices[[TARGET]], prices[factors].ffill()], axis=1)
        returns = np.diff(np.log(levels.to_numpy(dtype=float)), axis=0)
        n = len(returns)
        if n < WINDOW + MAX_LAG:
            return {TARGET: 0.0}

        # Rows n-30 .. n-1 are the observations; row n is session t+1.
        rows = np.arange(n - WINDOW, n + 1)
        regressors = [np.ones(len(rows))]
        for column, (_, lags) in enumerate(FACTOR_LAGS, start=1):
            regressors.extend(returns[rows - lag, column] for lag in range(1, lags + 1))
        design = np.column_stack(regressors)

        observed = returns[n - WINDOW:n, 0]
        if not (np.isfinite(design).all() and np.isfinite(observed).all()):
            return None

        coefficients = np.linalg.lstsq(design[:-1], observed, rcond=None)[0]
        forecast = float(design[-1] @ coefficients)

        if forecast > 0.0:
            return {TARGET: 1.0}
        if forecast < 0.0:
            return {TARGET: 0.0}
        return None
