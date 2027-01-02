"""WTI-Brent spread Bollinger bands with a Kalman-filter hedge ratio.

Paper: Lubnau, T. M. (2014), "Spread trading strategies in the crude oil futures
market", European University Viadrina Frankfurt (Oder), Department of Business
Administration and Economics, Discussion Paper No. 353.
https://www.econstor.eu/bitstream/10419/96520/1/783913591.pdf

Rules (meta.json "rules"):
1. Each NYSE session t, use the daily settlement-based closes of WTI (CL=F) and
   Brent (BZ=F) futures, all history available up to and including t, keeping
   only dates where both prices exist (expanding window).
2. Model the hedge relation as a dynamic linear regression:
   WTI_s = b1_s + b2_s * Brent_s + noise, with noise variance fixed at 0.0025.
   b1 and b2 follow independent random walks (identity evolution matrix,
   diagonal state covariance W). The Kalman filter starts from prior mean 1.0
   for both coefficients and prior covariance 1e7 times the identity.
3. On each day t, estimate the two diagonal variances of W by maximum
   likelihood, using the Gaussian log-likelihood of the one-step-ahead WTI
   forecast errors on data through t only. Then run the Kalman filter over that
   data with the estimates.
4. From that run, form p_s = WTI_s - b2_s * Brent_s, where b2_s is the filtered
   slope after the observation of date s. The intercept is not subtracted.
5. z_t = (p_t - mean of the last 20 values of p) / (sample standard deviation of
   the last 20 values of p). Both windows include day t.
6. When flat: if z_t <= -2, buy the spread (long WTI, short Brent). If z_t >= 2,
   sell the spread (short WTI, long Brent).
7. Close a long spread when z_t >= 0 and a short spread when z_t <= 0. If on the
   same day z_t also reaches the opposite entry threshold, reverse straight into
   the opposite position. No stop-loss or time limit.
8. A position is one unit of WTI against b2_t units of Brent. On the entry day
   and on every later day the trade is held, set the WTI leg to 100% of NAV and
   the Brent leg to b2_t * Brent_t / WTI_t of NAV with the opposite sign. If the
   sum of absolute weights exceeds 2, scale both legs down proportionally.
9. When there is no open position, hold cash.

Implementation notes
* The maximum likelihood search is deterministic: the filter is run at once over
  a grid of (W11, W22) pairs (0 and half-decade steps from 1e-8 to 10 each),
  then over a finer grid (0.1 decade steps, half a decade either side) around the
  best pair. Everything is recomputed at each decision; no state is kept.
* The covariance update uses the 2x2 identity
  C = (det(R) u u' + V R) / Q with u = (-Brent, 1) and carries det(C) along.
  It equals the usual R - R x x' R / Q but avoids the loss of precision that the
  1e7 prior with a 0.0025 noise variance would cause.
* The first signal waits for 250 joint observations (the rules set no minimum).
* Dates with a missing or non-positive price are skipped. If the decision date
  is one of them, nothing is traded.
* The direction of the open trade is the sign of the WTI weight in ctx.holdings.
* If the 20-day standard deviation is zero, the current direction is kept.
* If b2_t is negative the weight formula applies as written (both legs then have
  the same sign).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WTI = "CL=F"
BRENT = "BZ=F"

NOISE_VAR = 0.0025
PRIOR_MEAN = 1.0
PRIOR_VAR = 1e7

Z_WINDOW = 20
ENTRY_Z = 2.0
EXIT_Z = 0.0
MIN_OBS = 250
MAX_GROSS = 2.0

COARSE_GRID = np.concatenate(([0.0], 10.0 ** np.linspace(-8.0, 1.0, 19)))
REFINE_FACTORS = 10.0 ** np.linspace(-0.5, 0.5, 11)
NEAR_ZERO_GRID = np.array([0.0, 1e-10, 1e-9, 1e-8])


def _pairs(first: np.ndarray, second: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Every combination of the two candidate lists, as two flat arrays."""
    grid_first, grid_second = np.meshgrid(first, second, indexing="ij")
    return grid_first.ravel(), grid_second.ravel()


def _around(best: float) -> np.ndarray:
    """Finer candidates around the best coarse value of one variance."""
    return best * REFINE_FACTORS if best > 0.0 else NEAR_ZERO_GRID


def _kalman(
    y: np.ndarray, x: np.ndarray, w1: np.ndarray, w2: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Filter y = b1 + b2 * x for every (w1, w2) pair at once.

    Returns the log-likelihood (without the constant) per pair and the filtered
    slopes of the last Z_WINDOW dates (dates x pairs).
    """
    size = w1.size
    b1 = np.full(size, PRIOR_MEAN)
    b2 = np.full(size, PRIOR_MEAN)
    c11 = np.full(size, PRIOR_VAR)
    c22 = np.full(size, PRIOR_VAR)
    c12 = np.zeros(size)
    det_c = np.full(size, PRIOR_VAR * PRIOR_VAR)
    w_product = w1 * w2
    loss = np.zeros(size)
    slopes = np.empty((Z_WINDOW, size))
    first_kept = len(y) - Z_WINDOW

    for s, (y_s, x_s) in enumerate(zip(y.tolist(), x.tolist())):
        r11 = c11 + w1
        r22 = c22 + w2
        det_r = det_c + c11 * w2 + c22 * w1 + w_product
        rx1 = r11 + c12 * x_s
        rx2 = c12 + r22 * x_s
        q = rx1 + rx2 * x_s + NOISE_VAR
        error = y_s - b1 - b2 * x_s
        scaled = error / q
        b1 = b1 + rx1 * scaled
        b2 = b2 + rx2 * scaled
        c11 = (det_r * (x_s * x_s) + NOISE_VAR * r11) / q
        c22 = (det_r + NOISE_VAR * r22) / q
        c12 = (NOISE_VAR * c12 - det_r * x_s) / q
        det_c = det_r * NOISE_VAR / q
        loss += np.log(q) + error * scaled
        if s >= first_kept:
            slopes[s - first_kept] = b2

    return -0.5 * loss, slopes


def _filtered_slopes(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Last Z_WINDOW filtered slopes under the maximum likelihood variances."""
    w1, w2 = _pairs(COARSE_GRID, COARSE_GRID)
    likelihood, _ = _kalman(y, x, w1, w2)
    best = int(np.argmax(likelihood))

    w1, w2 = _pairs(_around(float(w1[best])), _around(float(w2[best])))
    likelihood, slopes = _kalman(y, x, w1, w2)
    return slopes[:, int(np.argmax(likelihood))]


class Strategy(BaseStrategy):
    universe = ["CL=F", "BZ=F"]
    rebalance = "D"
    lookback = MIN_OBS
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        wti = prices[WTI].to_numpy(dtype=float)
        brent = prices[BRENT].to_numpy(dtype=float)
        valid = np.isfinite(wti) & np.isfinite(brent) & (wti > 0.0) & (brent > 0.0)
        if not valid[-1] or int(valid.sum()) < MIN_OBS:
            return None
        wti = wti[valid]
        brent = brent[valid]

        slopes = _filtered_slopes(wti, brent)
        spread = wti[-Z_WINDOW:] - slopes * brent[-Z_WINDOW:]
        deviation = float(np.std(spread, ddof=1))

        held = ctx.holdings.get(WTI, 0.0)
        side = 1 if held > 0.0 else -1 if held < 0.0 else 0

        if deviation > 0.0:
            z = float(spread[-1] - np.mean(spread)) / deviation
            if z <= -ENTRY_Z:
                side = 1
            elif z >= ENTRY_Z:
                side = -1
            elif (side == 1 and z >= EXIT_Z) or (side == -1 and z <= EXIT_Z):
                side = 0

        if side == 0:
            return {WTI: 0.0, BRENT: 0.0}

        ratio = float(slopes[-1] * brent[-1] / wti[-1])
        wti_weight = float(side)
        brent_weight = -side * ratio
        gross = abs(wti_weight) + abs(brent_weight)
        if gross > MAX_GROSS:
            # The tiny margin keeps rounding from pushing the sum above the cap.
            scale = (MAX_GROSS - 1e-12) / gross
            wti_weight *= scale
            brent_weight *= scale
        return {WTI: wti_weight, BRENT: brent_weight}
