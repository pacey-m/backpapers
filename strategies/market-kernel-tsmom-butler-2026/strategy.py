"""Market-level nonlinear (kernel regression) time series momentum.

Paper: Butler, A., Zawadzki, M. and Butler, A. (2026), "Idiosyncratic Market
Effects in Global Time Series Momentum", arXiv:2611.15646.

Rules (meta.json "rules"):
1. Universe: the 32 ETFs listed in instruments. Use daily simple returns
   r_t = P_t / P_{t-1} - 1 from adjusted closes. Rebalance every session (D) at
   the close; the engine executes at the next session's close.
2. Volatility estimate: sigma_hat_t is the exponentially weighted standard
   deviation of daily returns with span 40 sessions (pandas ewm(span=40).std()
   of daily returns), in daily units.
3. Features: for n in {21, 126, 252} sessions, x_n,t = sum of the last n daily
   returns (r_{t-n+1} .. r_t), divided by sqrt(n) times the sample standard
   deviation of those same n returns. Winsorize x at -10 and +10. Then bin it
   into 256 equal-width bins spanning [-10, 10] and replace the value with its
   bin centre.
4. Responses: for m in {1, 5, 21},
   y_m,s = (1/sqrt(m)) * sum over i = 0..m-1 of r_{s+i+2} / sigma_hat_{s+i}.
   This is the forward volatility-adjusted return from the close after the
   signal day, so it reflects next-close execution.
5. Training set at decision date t, per market, feature n and horizon m: all
   past dates s in the available price window where x_n,s and sigma_hat are
   defined and the response is fully realised, i.e. s + m + 1 <= t. Rows with
   missing prices are dropped.
6. Augment each training set with its mirror image: add (-x, -y) for every
   (x, y). This makes the fitted curve odd-symmetric, with zero prediction at
   x = 0.
7. Model: Nadaraya-Watson kernel regression with a Gaussian kernel and
   bandwidth 0.30. The prediction at a point x0 is the kernel-weighted average
   of the training y values, with weights exp(-0.5 * ((x_j - x0)/0.30)^2).
   A separate model is fitted for each market, feature and horizon
   (32 x 3 x 3 models), refitted at every decision date.
8. Predictions at date t, for each market and feature n: (a) daily-horizon
   model evaluated at x_n,t; (b) weekly-horizon model evaluated at each of
   x_n,t-4 .. x_n,t and averaged; (c) monthly-horizon model evaluated at each
   of x_n,t-20 .. x_n,t and averaged. The market's signal is the simple average
   of these 9 numbers (3 features x 3 horizons).
9. Raw position per market = signal / sigma_hat_t. A market whose model for any
   feature or horizon has fewer than 250 non-augmented training rows gets a raw
   position of 0.
10. Portfolio scaling: compute the hypothetical daily return series of the raw
    position vector over the last 252 sessions (each day's ETF returns times
    today's raw positions, summed). Annualise its standard deviation with
    sqrt(252). Multiply all raw positions by 0.20 divided by that annualised
    volatility.
11. Cap: if the sum of absolute weights exceeds 2, scale all weights down
    proportionally so it equals 2. Positions can be long or short; any capital
    not used stays in cash, which earns nothing.

Implementation notes
* Everything is computed on the price window passed in (lookback = 700
  sessions). Each ticker's NaN prices are dropped before computing returns.
* sigma_hat uses pandas ewm(span=40, adjust=True).std() (bias-corrected).
  Feature std is the sample std (ddof=1). A zero-variance window gives an
  infinite x, which winsorizing maps to +/-10; 0/0 stays NaN (undefined).
  A zero sigma_hat makes that response undefined (dropped).
* The forward-response condition s + m + 1 <= t holds automatically: responses
  that need returns after t are NaN and are dropped.
* Bin index = floor((x + 10) / (20/256)), clipped to [0, 255], so x = 10 falls
  in the last bin.
* Kernel weights are computed relative to the closest training point for each
  evaluation point (the same ratio, numerically safer against underflow).
* For the 5- and 21-day averaged predictions, NaN feature values are skipped
  (the available ones are averaged). If x_n,t itself or sigma_hat_t is
  undefined, or sigma_hat_t is 0, the market's raw position is 0.
* Portfolio volatility uses the sample std (ddof=1) of the last 252 daily
  hypothetical returns, with missing ETF returns counted as 0. If it is zero or
  NaN (e.g. all raw positions are 0), all weights are 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FEATURE_WINDOWS = (21, 126, 252)
HORIZONS = (1, 5, 21)
PRED_AVG = {1: 1, 5: 5, 21: 21}
EWM_SPAN = 40
X_CLIP = 10.0
N_BINS = 256
BANDWIDTH = 0.30
MIN_TRAIN_ROWS = 250
VOL_WINDOW = 252
TARGET_VOL = 0.20
MAX_GROSS = 2.0


def _bin(x: pd.Series) -> pd.Series:
    width = 2.0 * X_CLIP / N_BINS
    clipped = x.clip(-X_CLIP, X_CLIP)
    idx = np.floor((clipped.to_numpy(dtype=float) + X_CLIP) / width)
    idx = np.clip(idx, 0, N_BINS - 1)
    centres = -X_CLIP + (idx + 0.5) * width
    return pd.Series(centres, index=x.index)


def _nw_predict(x_tr: np.ndarray, y_tr: np.ndarray, x_eval: np.ndarray) -> np.ndarray:
    xs = np.concatenate([x_tr, -x_tr])
    ys = np.concatenate([y_tr, -y_tr])
    d2 = ((xs[:, None] - x_eval[None, :]) / BANDWIDTH) ** 2
    d2 = d2 - d2.min(axis=0, keepdims=True)
    w = np.exp(-0.5 * d2)
    return (w * ys[:, None]).sum(axis=0) / w.sum(axis=0)


def _raw_position(p: pd.Series) -> float:
    p = p.dropna()
    if len(p) < 3:
        return 0.0
    r = p / p.shift(1) - 1.0
    sigma = r.ewm(span=EWM_SPAN).std()
    sigma_t = float(sigma.iloc[-1])
    if not math.isfinite(sigma_t) or sigma_t <= 0.0:
        return 0.0

    z = (r.shift(-2) / sigma).replace([np.inf, -np.inf], np.nan)
    responses = {
        m: z.rolling(m).sum().shift(-(m - 1)) / math.sqrt(m) for m in HORIZONS
    }

    preds: list[float] = []
    for n in FEATURE_WINDOWS:
        x_raw = r.rolling(n).sum() / (math.sqrt(n) * r.rolling(n).std())
        defined = x_raw.notna()
        x = _bin(x_raw.fillna(0.0)).where(defined)
        if not math.isfinite(float(x.iloc[-1])) if pd.notna(x.iloc[-1]) else True:
            return 0.0
        for m in HORIZONS:
            y = responses[m]
            mask = x.notna() & y.notna() & sigma.notna()
            if int(mask.sum()) < MIN_TRAIN_ROWS:
                return 0.0
            x_eval = x.iloc[-PRED_AVG[m]:].dropna().to_numpy(dtype=float)
            pr = _nw_predict(
                x[mask].to_numpy(dtype=float), y[mask].to_numpy(dtype=float), x_eval
            )
            preds.append(float(np.mean(pr)))

    signal = float(np.mean(preds))
    raw = signal / sigma_t
    return raw if math.isfinite(raw) else 0.0


class Strategy(BaseStrategy):
    universe = [
        "IEI", "IEF", "TLT", "BWX",
        "FXE", "FXY", "FXB", "FXA", "FXC", "FXF", "UUP",
        "SPY", "EWJ", "EWG", "EWU", "EWQ", "EWH", "EWC", "EWA",
        "USO", "BNO", "UNG", "UGA",
        "GLD", "SLV", "CPER", "PPLT", "PALL",
        "CORN", "WEAT", "SOYB", "CANE",
    ]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        zero = {t: 0.0 for t in self.universe}
        raw = pd.Series({t: _raw_position(prices[t]) for t in self.universe})
        if not (raw.abs() > 0).any():
            return zero

        rets = (prices / prices.shift(1) - 1.0).iloc[-VOL_WINDOW:].fillna(0.0)
        port = (rets[self.universe] * raw).sum(axis=1)
        vol = float(port.std()) * math.sqrt(252.0)
        if not math.isfinite(vol) or vol <= 0.0:
            return zero

        w = raw * (TARGET_VOL / vol)
        gross = float(w.abs().sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)
        return {t: (float(w[t]) if math.isfinite(float(w[t])) else 0.0) for t in self.universe}
