"""Virtue of Complexity: random-feature ridge market timing.

Paper: Kelly, B., Malamud, S. and Zhou, K. (2023), "The Virtue of Complexity in
Return Prediction", The Journal of Finance. doi:10.1111/jofi.13298

Rules (meta.json "rules"):
1. Decide at each month-end session. Use the SPY daily closes available, about
   700 sessions of history, to build month-end observations.
2. Predictors (6) at each month-end t: SPY 1-month return, 3-month return,
   6-month return, 12-month return (month-end to month-end), the ratio of the
   month-end close to its 10-month average of month-end closes minus 1, and the
   realised daily volatility over the last 21 sessions. Standardise each
   predictor with the mean and standard deviation of the training sample only.
3. Target: the SPY return over the following month. Training sample: the most
   recent 24 month-end observations for which the next-month return is known
   (fewer if history is short, minimum 18; otherwise hold SHY).
4. Features: P = 1000 random Fourier features. Draw the weight matrix W (1000x6)
   from N(0, gamma^2) with gamma = 2 and phases from U(0, 2*pi), using a fixed
   numpy seed (42). Features are sin(W x + b) and cos(W x + b) scaled by
   1/sqrt(P).
5. Fit ridge regression of the demeaned target on the features with penalty
   z = 1.0 (P much larger than T). Use the dual form (T x T kernel) for speed.
   Add back the training mean of the target. The forecast pred is the predicted
   next-month SPY return for the current month-end.
6. Position: w = clip(pred / (2 * var_m), 0, 1.5), where var_m is the variance
   of monthly SPY returns over the training sample. Hold w in SPY and put
   1 - min(w, 1) in SHY. No shorting.
7. Trades execute at the next session's close under the engine's standard
   convention.

Implementation notes
* Month-end observations are the last close of each calendar month in the
  window; the decision date's close is the current (latest) month-end. (The
  engine's forced first decision is not a month-end; its latest close stands in.)
* Random numbers: the validator forbids ``np.random``, so W and b come from a
  deterministic counter-based SplitMix64 generator seeded with 42 (uniforms),
  with Box-Muller for the normals. The draws are fixed and reproducible but are
  not the same numbers numpy's default_rng(42) would give.
* "1000 random Fourier features" read as 1000 rows of W, each giving a sin and a
  cos column (2000 columns), all scaled by 1/sqrt(1000).
* Realised volatility is the (unannualised) standard deviation of the last 21
  daily returns ending at each month-end; scaling is irrelevant after
  standardisation. A predictor with zero training std is left unscaled (std 1).
* Dual ridge: pred = mean(y) + k(x_now)' (K + z I)^-1 (y - mean(y)), K = S S'.
* var_m is the population variance (ddof 0) of the training targets (the
  monthly SPY returns of the training sample).
* Fewer than 18 training observations, NaN predictors or forecast, or
  var_m <= 0: hold 100% SHY.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SEED = 42
N_FEATURES = 1000
N_PREDICTORS = 6
GAMMA = 2.0
RIDGE_Z = 1.0
TRAIN_MONTHS = 24
MIN_TRAIN = 18
VOL_WINDOW = 21
MA_MONTHS = 10
MAX_WEIGHT = 1.5


def _uniforms(n: int, start: int) -> np.ndarray:
    """Deterministic uniforms in (0, 1) from SplitMix64 at counters start+1..start+n."""
    idx = np.arange(start + 1, start + n + 1, dtype=np.uint64)
    z = np.uint64(SEED) + idx * np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return ((z >> np.uint64(11)).astype(np.float64) + 0.5) / float(2 ** 53)


def _random_params() -> tuple[np.ndarray, np.ndarray]:
    """Fixed W (P x 6) ~ N(0, gamma^2) and phases b ~ U(0, 2*pi)."""
    n = N_FEATURES * N_PREDICTORS
    u1 = _uniforms(n, 0)
    u2 = _uniforms(n, n)
    normals = np.sqrt(-2.0 * np.log(u1)) * np.cos(2.0 * math.pi * u2)
    w = GAMMA * normals.reshape(N_FEATURES, N_PREDICTORS)
    b = 2.0 * math.pi * _uniforms(N_FEATURES, 2 * n)
    return w, b


def _features(x: np.ndarray, w: np.ndarray, b: np.ndarray) -> np.ndarray:
    proj = x @ w.T + b
    return np.hstack([np.sin(proj), np.cos(proj)]) / math.sqrt(N_FEATURES)


class Strategy(BaseStrategy):
    universe = ["SPY", "SHY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {"SPY": 0.0, "SHY": 1.0}
        spy = prices["SPY"]
        me = spy.groupby(spy.index.to_period("M")).last()
        vol = spy.pct_change().rolling(VOL_WINDOW).std()
        vol_me = vol.groupby(vol.index.to_period("M")).last()

        preds = pd.DataFrame({
            "r1": me / me.shift(1) - 1.0,
            "r3": me / me.shift(3) - 1.0,
            "r6": me / me.shift(6) - 1.0,
            "r12": me / me.shift(12) - 1.0,
            "ma": me / me.rolling(MA_MONTHS).mean() - 1.0,
            "vol": vol_me,
        })
        target = (me.shift(-1) / me - 1.0).to_numpy(dtype=float)
        x_all = preds.to_numpy(dtype=float)

        valid = np.isfinite(x_all).all(axis=1)
        train_idx = np.flatnonzero(valid & np.isfinite(target))[-TRAIN_MONTHS:]
        if len(train_idx) < MIN_TRAIN or not valid[-1]:
            return cash

        x_train = x_all[train_idx]
        y_train = target[train_idx]
        mu = x_train.mean(axis=0)
        sd = x_train.std(axis=0)
        sd = np.where(sd > 0.0, sd, 1.0)
        xs_train = (x_train - mu) / sd
        xs_now = ((x_all[-1] - mu) / sd).reshape(1, -1)

        w, b = _random_params()
        s_train = _features(xs_train, w, b)
        s_now = _features(xs_now, w, b)

        y_mean = float(y_train.mean())
        kernel = s_train @ s_train.T
        alpha = np.linalg.solve(kernel + RIDGE_Z * np.eye(len(y_train)), y_train - y_mean)
        pred = y_mean + float((s_now @ s_train.T @ alpha)[0])

        var_m = float(np.var(y_train))
        if not math.isfinite(pred) or not math.isfinite(var_m) or var_m <= 0.0:
            return cash

        w_spy = min(max(pred / (2.0 * var_m), 0.0), MAX_WEIGHT)
        return {"SPY": float(w_spy), "SHY": float(1.0 - min(w_spy, 1.0))}
