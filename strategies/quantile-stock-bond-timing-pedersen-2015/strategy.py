"""Quantile-regression stock and bond timing.

Paper: Pedersen, T. Q. (2015), "Predictable Return Distributions",
Journal of Forecasting. doi:10.1002/for.2323

Rules (meta.json "rules"):
1. At each month-end, take up to the last 650 sessions of daily adjusted closes
   of SPY, IEF and SHY.
2. State variables at each session t: x1 = SPY 63-session return; x2 = log of
   the 21-session standard deviation of SPY daily returns; x3 = IEF 63-session
   return minus SHY 63-session return (a proxy for the term-structure state).
3. Targets: the 21-session forward return of SPY and of IEF from session t to
   t+21. Build the sample from sessions with a full 63-session look-back and a
   known 21-session forward return. Use every 5th session to reduce overlap.
4. For each of SPY and IEF, fit a median regression (least absolute deviations,
   quantile 0.5) of the forward return on a constant, x1, x2 and x3. Solve it by
   iteratively reweighted least squares: 50 iterations, weights
   1/max(|residual|, 1e-4), starting from the OLS solution. This is deterministic.
5. Evaluate the fitted model on the current state variables to get the forecast
   median 21-session return of each asset.
6. Target weights: SPY 0.5 if its forecast median is above 0, otherwise 0; IEF
   0.5 if its forecast median is above 0, otherwise 0. SHY always has weight 0.
   Any remainder is cash, and cash earns nothing.
7. Hold the weights until the next month-end. The strategy is expected to be
   fully invested only part of the time and to be in cash for the rest.

Implementation notes
* Forward returns are computed only inside the window passed in (which ends at
  the decision date), so the last 21 sessions have no target and there is no
  look-ahead. The current state uses data up to and including the decision date.
* The 21-session standard deviation is the sample standard deviation (ddof=1)
  of the 21 daily returns ending at t.
* "Every 5th session" is anchored at the most recent usable session and steps
  back 5 sessions at a time, so the newest usable observation is always in the
  sample (our reading; the rules do not say where to start the subsampling).
* Sessions with any non-finite state variable or target (e.g. zero volatility,
  whose log is -inf) are dropped from the sample.
* If fewer than 60 usable samples remain, the design matrix is rank-deficient,
  or the current state is not finite, all weights are 0. OLS start and IRLS
  steps are solved with numpy lstsq (rcond=None).
* The forced first decision (not a month-end) is treated like any other.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 650
MOM_LEN = 63
VOL_LEN = 21
HORIZON = 21
STEP = 5
MIN_SAMPLES = 60
IRLS_ITER = 50
RESID_FLOOR = 1e-4
WEIGHT = 0.5


def _lad(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Median regression by IRLS starting from OLS."""
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    for _ in range(IRLS_ITER):
        resid = y - X @ beta
        sw = np.sqrt(1.0 / np.maximum(np.abs(resid), RESID_FLOOR))
        beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    return beta


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "SHY"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0, "IEF": 0.0, "SHY": 0.0}
        p = prices.iloc[-WINDOW:]
        spy, ief, shy = p["SPY"], p["IEF"], p["SHY"]

        x1 = spy / spy.shift(MOM_LEN) - 1.0
        x2 = np.log(spy.pct_change(fill_method=None).rolling(VOL_LEN).std())
        x3 = (ief / ief.shift(MOM_LEN) - 1.0) - (shy / shy.shift(MOM_LEN) - 1.0)
        state = np.column_stack([np.ones(len(p)), x1.to_numpy(), x2.to_numpy(), x3.to_numpy()])

        fwd_spy = (spy.shift(-HORIZON) / spy - 1.0).to_numpy()
        fwd_ief = (ief.shift(-HORIZON) / ief - 1.0).to_numpy()

        usable = np.isfinite(state).all(axis=1) & np.isfinite(fwd_spy) & np.isfinite(fwd_ief)
        rows = np.flatnonzero(usable)[::-1][::STEP][::-1]
        if len(rows) < MIN_SAMPLES:
            return flat

        X = state[rows]
        if np.linalg.matrix_rank(X) < X.shape[1]:
            return flat

        current = state[-1]
        if not np.isfinite(current).all():
            return flat

        out = dict(flat)
        for ticker, fwd in (("SPY", fwd_spy), ("IEF", fwd_ief)):
            beta = _lad(X, fwd[rows])
            forecast = float(current @ beta)
            if np.isfinite(forecast) and forecast > 0.0:
                out[ticker] = WEIGHT
        return out
