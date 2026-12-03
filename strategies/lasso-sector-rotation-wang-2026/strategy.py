"""LASSO-forecast long-short sector rotation.

Paper: Wang, K. (2026), "Sector Return Predictability Revisited: Machine
Learning, Traditional Time Series Models and the Fragility of Out-of-Sample
Evidence", Advances in Economics Management and Political Sciences, 209-222.
doi:10.54254/2754-1169/2026.ab39593

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLRE, XLU, XLV, XLY. Use daily log
   returns of adjusted closes: r(i,t) = ln(P(i,t)/P(i,t-1)).
2. Market return m(t) is the equal-weighted average of the ten sector log
   returns on day t. Cross-sector return c(i,t) is the average log return of
   the other nine sectors on day t.
3. Volatility index v(t) is the 21-session rolling standard deviation of m,
   times sqrt(252), times 100. dv(t) = v(t) - v(t-1).
4. Features for sector i at day t (all known at the close of t), 21 in total:
   own returns r(i,t), ..., r(i,t-4) (5 lags); own absolute returns
   |r(i,t)|, ..., |r(i,t-3)| (4 lags); market returns m(t), ..., m(t-4)
   (5 lags); cross-sector returns c(i,t), ..., c(i,t-4) (5 lags); v(t); dv(t).
5. Target for sector i at day t: the cumulative log return over the next 22
   sessions, y(i,t) = r(i,t+1) + ... + r(i,t+22).
6. At each month-end rebalance date T, fit one LASSO per sector. Training rows
   are every day t in the available history with complete features and with
   t + 22 <= T, so the target is fully observed by T (expanding window over
   the sessions the engine provides).
7. Standardise each feature with the mean and standard deviation of that
   sector's training rows. Fit an unpenalised intercept. The objective is
   (1/(2n)) * SSE + alpha * sum |beta|, with alpha = 0.05 * std(training
   targets of that sector), solved by coordinate descent.
8. Forecast sector i's next-22-session return from its feature row at T,
   standardised with the training-row means and standard deviations.
9. Rank the ten sectors by forecast. Weight +1/3 on each of the three highest
   forecasts and -1/3 on each of the three lowest; all others 0 (dollar
   neutral, gross 2).
10. Hold the weights until the next month-end. If fewer than 250 complete
    training rows exist for any sector, return all weights 0.

Implementation notes
* lookback = 540 sessions rather than ~700: XLRE only has prices from
  2015-10-08, and the engine's warm-up for the first decision (just before
  2018-01-01) must start on or after that date. The training window is still
  "all available history" in the window (about 500 complete training rows,
  well above the 250 minimum), but it is shorter than the ~700 sessions the
  meta's rule 6 mentions as an approximation.
* Standard deviations used for standardisation and for alpha are population
  standard deviations (ddof=0); the 21-session rolling volatility uses the
  pandas default (ddof=1). A feature with zero training standard deviation is
  set to 0 (its coefficient stays 0).
* Coordinate descent: beta = 0, intercept = mean(y); up to 1000 sweeps or
  until the largest absolute change in beta is below 1e-6; the intercept is
  re-centred as mean(y - X beta) after each sweep.
* m(t) is NaN if any sector return is missing that day; rows with any missing
  feature or target are dropped. If the feature row at T is incomplete for
  any sector, all weights are 0 (simplest reading).
* Forecast ties are broken by ticker order in ``universe``.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 22
VOL_WINDOW = 21
RET_LAGS = 5
ABS_LAGS = 4
MKT_LAGS = 5
CROSS_LAGS = 5
ALPHA_MULT = 0.05
MAX_SWEEPS = 1000
TOL = 1e-6
MIN_ROWS = 250
N_LEG = 3
LEG_WEIGHT = 1.0 / 3.0


def _lasso(x: np.ndarray, y: np.ndarray, alpha: float) -> tuple[float, np.ndarray]:
    """Coordinate-descent LASSO on standardised x with an unpenalised intercept."""
    n, p = x.shape
    beta = np.zeros(p)
    b0 = float(y.mean())
    resid = y - b0
    denom = (x * x).sum(axis=0) / n
    for _ in range(MAX_SWEEPS):
        max_change = 0.0
        for j in range(p):
            if denom[j] <= 0.0:
                continue
            xj = x[:, j]
            old = beta[j]
            rho = float(xj @ (resid + xj * old)) / n
            new = math.copysign(max(abs(rho) - alpha, 0.0), rho) / denom[j]
            if new != old:
                resid = resid - xj * (new - old)
                beta[j] = new
                max_change = max(max_change, abs(new - old))
        new_b0 = float((y - x @ beta).mean())
        resid = resid - (new_b0 - b0)
        b0 = new_b0
        if max_change < TOL:
            break
    return b0, beta


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        px = prices[self.universe].astype(float)
        r = np.log(px / px.shift(1))
        m = r.mean(axis=1, skipna=False)
        total = r.sum(axis=1, skipna=False)
        v = m.rolling(VOL_WINDOW).std() * math.sqrt(252.0) * 100.0
        dv = v.diff()
        n_sec = len(self.universe)

        forecasts: list[float] = []
        for t in self.universe:
            ri = r[t]
            ci = (total - ri) / (n_sec - 1)
            cols = [ri.shift(k) for k in range(RET_LAGS)]
            cols += [ri.abs().shift(k) for k in range(ABS_LAGS)]
            cols += [m.shift(k) for k in range(MKT_LAGS)]
            cols += [ci.shift(k) for k in range(CROSS_LAGS)]
            cols += [v, dv]
            feats = np.column_stack([c.to_numpy(dtype=float) for c in cols])
            target = ri.rolling(HORIZON).sum().shift(-HORIZON).to_numpy(dtype=float)

            x_now = feats[-1]
            if not np.all(np.isfinite(x_now)):
                return flat
            ok = np.all(np.isfinite(feats), axis=1) & np.isfinite(target)
            if int(ok.sum()) < MIN_ROWS:
                return flat
            x_tr = feats[ok]
            y_tr = target[ok]

            mu = x_tr.mean(axis=0)
            sd = x_tr.std(axis=0)
            safe_sd = np.where(sd > 0.0, sd, 1.0)
            z_tr = np.where(sd > 0.0, (x_tr - mu) / safe_sd, 0.0)
            z_now = np.where(sd > 0.0, (x_now - mu) / safe_sd, 0.0)

            alpha = ALPHA_MULT * float(y_tr.std())
            b0, beta = _lasso(z_tr, y_tr, alpha)
            f = b0 + float(z_now @ beta)
            if not math.isfinite(f):
                return flat
            forecasts.append(f)

        order = sorted(range(n_sec), key=lambda i: (-forecasts[i], i))
        out = dict(flat)
        for i in order[:N_LEG]:
            out[self.universe[i]] = LEG_WEIGHT
        for i in order[-N_LEG:]:
            out[self.universe[i]] = -LEG_WEIGHT
        return out
