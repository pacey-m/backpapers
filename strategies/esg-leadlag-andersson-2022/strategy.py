"""ESG equity returns as a lead signal for commodities and currencies.

Paper: Andersson, E., Hoque, M., Rahman, M. L., Uddin, G. S. and Jayasekera, R.
(2022), "ESG investment: What do we learn from its interaction with stock,
currency and commodity markets?", International Journal of Finance & Economics.
doi:10.1002/ijfe.2341

Rules (meta.json "rules"):
1. Signal instrument: SUSA. Its weight is always 0. Traded instruments: GLD,
   SLV, USO, DBB, DBA, FXE, FXB, FXY, FXA, FXC.
2. Rebalance on the last session of each week. Build weekly closes from the last
   available adjusted close of each week, and weekly simple returns from
   consecutive weekly closes.
3. For each traded ETF i, take the latest 104 weekly observations ending in the
   current week t and estimate by ordinary least squares:
   r_i(w) = a + b * r_i(w-1) + c * r_SUSA(w-1) + error, for w = t-103 to t.
   This needs 105 weekly returns (106 weekly closes).
4. Compute the ESG part of next week's forecast: f_i = c * (r_SUSA(t) - m),
   where m is the mean of the 104 lagged SUSA returns used as the regressor. The
   constant and the ETF's own lag are controls only and do not enter the signal.
5. Give ETF i a weight of +0.10 if f_i is above 0, -0.10 if f_i is below 0, and
   0 if f_i equals 0 or the regression cannot be estimated.
6. Gross exposure is therefore at most 1.0. The rest of the capital stays in
   cash. There is no volatility scaling and no significance filter.

Implementation notes
* Weeks are calendar weeks ending on Friday. The decision date's close is the
  close of the current week t. (At the engine's one forced initial decision,
  which need not be a week-end, the latest close stands in for it.)
* All 104 regression rows must have r_i(w), r_i(w-1) and r_SUSA(w-1); otherwise
  the ETF gets weight 0. It also gets 0 if the regressors are collinear or
  r_SUSA(t) is missing.
* |f_i| below 1e-12 counts as zero.
* lookback = 540 sessions always covers at least the 106 weekly closes needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SUSA"
TRADED = ["GLD", "SLV", "USO", "DBB", "DBA", "FXE", "FXB", "FXY", "FXA", "FXC"]
WINDOW = 104
SLICE = 0.10
ZERO_TOL = 1e-12


class Strategy(BaseStrategy):
    universe = ["SUSA", "GLD", "SLV", "USO", "DBB", "DBA", "FXE", "FXB", "FXY", "FXA", "FXC"]
    rebalance = "W"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices.groupby(prices.index.to_period("W-FRI")).last()
        returns = weekly / weekly.shift(1) - 1.0
        lagged = returns.shift(1)

        target = {ticker: 0.0 for ticker in self.universe}
        if len(returns) < WINDOW:
            return target

        signal_now = float(returns[SIGNAL].iloc[-1])
        signal_lag = lagged[SIGNAL].iloc[-WINDOW:].to_numpy(dtype=float)
        if not np.isfinite(signal_now) or not np.isfinite(signal_lag).all():
            return target
        surprise = signal_now - float(signal_lag.mean())

        for ticker in TRADED:
            y = returns[ticker].iloc[-WINDOW:].to_numpy(dtype=float)
            own_lag = lagged[ticker].iloc[-WINDOW:].to_numpy(dtype=float)
            if not np.isfinite(y).all() or not np.isfinite(own_lag).all():
                continue
            design = np.column_stack([np.ones(WINDOW), own_lag, signal_lag])
            coefs, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
            if rank < design.shape[1]:
                continue
            forecast = float(coefs[2]) * surprise
            if forecast >= ZERO_TOL:
                target[ticker] = SLICE
            elif forecast <= -ZERO_TOL:
                target[ticker] = -SLICE
        return target
