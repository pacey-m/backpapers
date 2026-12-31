"""Variance risk premium covariance long-short across asset classes.

Paper: Bali, T. G. and Zhou, H. (2016), "Risk, Uncertainty, and Expected
Returns", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109016000417

Rules (meta.json "rules"):
1. Trade 23 ETFs (SPY, QQQ, DIA, SHY, IEI, IEF, TLT, USO, UGA, UNG, GLD, SLV,
   CPER, PPLT, CORN, SOYB, WEAT, FXE, FXY, FXB, FXA, FXC, FXF), deciding at the
   last session of each month using only data up to that date; ^VIX and ^GSPC
   are signals with zero weight.
2. For every session s in the available history (up to about 700 sessions),
   compute IV_s = VIX_s^2 / 12 and RV_s = the sum of the squared daily
   close-to-close percentage log returns of ^GSPC over the 21 sessions ending
   at s.
3. Fit by OLS RV_(s+21) = a + b * IV_s + c * RV_s over all s whose 21-session
   forward window has ended by the decision date. Then VRP_s = IV_s -
   (a + b * IV_s + c * RV_s) for every s with IV_s and RV_s, including the
   decision date.
4. Fit an AR(1) with intercept to the daily VRP series and to each ETF's daily
   return series. On each set of residuals fit a GARCH(1,1) by Gaussian maximum
   likelihood, and form standardised residuals and the one-step-ahead
   conditional volatility forecast.
5. For each ETF, fit a mean-reverting DCC between its standardised residuals u_i
   and those of VRP u_v: q_(t+1) = qbar + a1 * (u_i,t * u_v,t - qbar) +
   a2 * (q_t - qbar) for the cross term and the same recursion for the two
   diagonal terms (target 1), with qbar the sample correlation, a1 >= 0,
   a2 >= 0, a1 + a2 < 1, estimated by bivariate maximum likelihood. The forecast
   covariance is the one-step-ahead correlation times the two one-step-ahead
   volatility forecasts.
6. Rank the ETFs with a valid forecast by their covariance with VRP. Long the
   highest floor(N/3) with equal weights summing to +100% of NAV, short the
   lowest floor(N/3) with equal weights summing to -100% of NAV; the middle ETFs
   have zero weight.
7. Hold the positions until the next month-end, then re-estimate everything and
   re-form both legs.

Implementation notes
* An ETF is ranked only with at least 500 joint daily observations with VRP.
  With fewer than 6 valid ETFs, no position is held.
* Ties in the covariance are broken by the order of the ETF list in rule 1.
* Returns are simple returns without forward-filling. Missing observations are
  skipped: they neither enter a likelihood nor update a variance or q.
* Maximum likelihood uses a deterministic coarse-to-fine grid search. GARCH is
  searched over (omega, alpha, beta) through the unconditional variance, the
  persistence alpha + beta (at most 0.9999) and alpha's share of it. DCC is
  searched over (a1, a2) in the same way.
* GARCH variance starts at the sample variance of the residuals. DCC starts at
  qbar for the cross term and 1 for the diagonal terms.
* The engine's forced initial decision (not a month-end) is estimated the same
  way from the data up to that date.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = [
    "SPY", "QQQ", "DIA", "SHY", "IEI", "IEF", "TLT", "USO", "UGA", "UNG", "GLD", "SLV",
    "CPER", "PPLT", "CORN", "SOYB", "WEAT", "FXE", "FXY", "FXB", "FXA", "FXC", "FXF",
]
VIX = "^VIX"
SPX = "^GSPC"

RV_WINDOW = 21
MIN_OBS = 500
MIN_VALID = 6

REFINEMENTS = 6
REFINE_OFFSETS = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])

# GARCH search: log(unconditional variance / sample variance), -log10(1 - persistence),
# square root of alpha's share of the persistence.
GARCH_AXES = [np.linspace(-2.0, 2.0, 5), np.linspace(0.0, 4.0, 9), np.linspace(0.0, 1.0, 7)]
GARCH_LOWER = np.array([-4.0, 0.0, 0.0])
GARCH_UPPER = np.array([4.0, 4.0, 1.0])

# DCC search: -log10(1 - a1 - a2), square root of a1's share of a1 + a2.
DCC_AXES = [np.linspace(0.0, 4.0, 9), np.linspace(0.0, 1.0, 9)]
DCC_LOWER = np.array([0.0, 0.0])
DCC_UPPER = np.array([4.0, 1.0])
MAX_CORR = 0.9999


def _mesh(axes: list[np.ndarray]) -> np.ndarray:
    return np.stack([g.ravel() for g in np.meshgrid(*axes, indexing="ij")])


def _search(
    loss: Callable[[np.ndarray], np.ndarray],
    axes: list[np.ndarray],
    lower: np.ndarray,
    upper: np.ndarray,
    n_series: int,
) -> np.ndarray:
    """Minimise ``loss`` for each series; returns parameters of shape (dims, series)."""
    candidates = np.repeat(_mesh(axes)[:, :, None], n_series, axis=2)
    offsets = _mesh([REFINE_OFFSETS] * len(axes))
    step = np.array([axis[1] - axis[0] for axis in axes])
    columns = np.arange(n_series)
    for stage in range(REFINEMENTS + 1):
        value = loss(candidates)
        value = np.where(np.isfinite(value), value, np.inf)
        centre = candidates[:, np.argmin(value, axis=0), columns]
        if stage < REFINEMENTS:
            candidates = np.clip(
                centre[:, None, :] + offsets[:, :, None] * step[:, None, None],
                lower[:, None, None],
                upper[:, None, None],
            )
            step = step / 2.0
    return centre


def _vrp_series(vix: pd.Series, spx: pd.Series) -> np.ndarray | None:
    implied = vix ** 2 / 12.0
    returns = 100.0 * np.log(spx).diff()
    realised = (returns ** 2).rolling(RV_WINDOW).sum()
    iv = implied.to_numpy(dtype=float)
    rv = realised.to_numpy(dtype=float)
    future = realised.shift(-RV_WINDOW).to_numpy(dtype=float)
    train = np.isfinite(iv) & np.isfinite(rv) & np.isfinite(future)
    if train.sum() < MIN_OBS:
        return None
    design = np.column_stack([np.ones(len(iv)), iv, rv])
    coef = np.linalg.lstsq(design[train], future[train], rcond=None)[0]
    return iv - design @ coef


def _ar1_residuals(series: np.ndarray) -> np.ndarray:
    resid = np.full(series.shape, np.nan)
    for j in range(series.shape[1]):
        current, lagged = series[1:, j], series[:-1, j]
        ok = np.isfinite(current) & np.isfinite(lagged)
        if ok.sum() < MIN_OBS:
            continue
        design = np.column_stack([np.ones(int(ok.sum())), lagged[ok]])
        coef = np.linalg.lstsq(design, current[ok], rcond=None)[0]
        column = resid[1:, j]
        column[ok] = current[ok] - design @ coef
    return resid


def _garch_params(theta: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    log_ratio, decay, root_share = theta
    persistence = 1.0 - 10.0 ** (-decay)
    alpha = persistence * root_share ** 2
    beta = persistence - alpha
    omega = np.exp(log_ratio) * (1.0 - persistence)
    return omega, alpha, beta


def _fit_garch(resid: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Standardised residuals and one-step-ahead volatility for each column."""
    mask = np.isfinite(resid)
    scale = np.sqrt(np.nanvar(resid, axis=0))
    scaled = np.where(mask, resid / scale, 0.0)
    squared = scaled ** 2

    def loss(theta: np.ndarray) -> np.ndarray:
        omega, alpha, beta = _garch_params(theta)
        h = np.ones(omega.shape)
        total = np.zeros(omega.shape)
        for t in range(len(squared)):
            total += np.where(mask[t], np.log(h) + squared[t] / h, 0.0)
            h = np.where(mask[t], omega + alpha * squared[t] + beta * h, h)
        return total

    best = _search(loss, GARCH_AXES, GARCH_LOWER, GARCH_UPPER, resid.shape[1])
    omega, alpha, beta = _garch_params(best)
    h = np.ones(resid.shape[1])
    standardised = np.full(resid.shape, np.nan)
    for t in range(len(squared)):
        standardised[t] = np.where(mask[t], scaled[t] / np.sqrt(h), np.nan)
        h = np.where(mask[t], omega + alpha * squared[t] + beta * h, h)
    return standardised, scale * np.sqrt(h)


def _dcc_filter(
    theta: np.ndarray,
    u: np.ndarray,
    v: np.ndarray,
    mask: np.ndarray,
    qbar: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Negative log-likelihood (up to constants) and next-period correlation."""
    decay, root_share = theta
    persistence = 1.0 - 10.0 ** (-decay)
    a1 = persistence * root_share ** 2
    a2 = persistence - a1
    cross = u * v
    u_sq = u ** 2
    v_sq = v ** 2
    q_iv = np.zeros(a1.shape) + qbar
    q_ii = np.ones(a1.shape)
    q_vv = np.ones(a1.shape)
    total = np.zeros(a1.shape)
    for t in range(len(u)):
        rho = np.clip(q_iv / np.sqrt(q_ii * q_vv), -MAX_CORR, MAX_CORR)
        det = 1.0 - rho ** 2
        term = np.log(det) + (u_sq[t] + v_sq[t] - 2.0 * rho * cross[t]) / det
        total += np.where(mask[t], term, 0.0)
        q_iv = np.where(mask[t], qbar + a1 * (cross[t] - qbar) + a2 * (q_iv - qbar), q_iv)
        q_ii = np.where(mask[t], 1.0 + a1 * (u_sq[t] - 1.0) + a2 * (q_ii - 1.0), q_ii)
        q_vv = np.where(mask[t], 1.0 + a1 * (v_sq[t] - 1.0) + a2 * (q_vv - 1.0), q_vv)
    next_rho = np.clip(q_iv / np.sqrt(q_ii * q_vv), -MAX_CORR, MAX_CORR)
    return total, next_rho


def _dcc_correlation(u: np.ndarray, uv: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """One-step-ahead DCC correlation of each column of ``u`` with ``uv``."""
    n_series = u.shape[1]
    qbar = np.array([
        np.corrcoef(u[mask[:, j], j], uv[mask[:, j]])[0, 1] for j in range(n_series)
    ])
    qbar = np.clip(qbar, -MAX_CORR, MAX_CORR)
    u_filled = np.where(mask, u, 0.0)
    v_filled = np.where(mask, uv[:, None], 0.0)

    def loss(theta: np.ndarray) -> np.ndarray:
        return _dcc_filter(theta, u_filled, v_filled, mask, qbar)[0]

    best = _search(loss, DCC_AXES, DCC_LOWER, DCC_UPPER, n_series)
    return _dcc_filter(best, u_filled, v_filled, mask, qbar)[1]


class Strategy(BaseStrategy):
    universe = ETFS + [VIX, SPX]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        vrp = _vrp_series(prices[VIX], prices[SPX])
        if vrp is None:
            return target
        closes = prices[ETFS]
        returns = (closes / closes.shift(1) - 1.0).to_numpy(dtype=float)
        resid = _ar1_residuals(np.column_stack([vrp, returns]))

        # Column 0 is VRP; column c >= 1 is ETFS[c - 1].
        cols = [
            j for j in range(resid.shape[1])
            if np.isfinite(resid[:, j]).sum() >= MIN_OBS and np.nanvar(resid[:, j]) > 0.0
        ]
        if 0 not in cols or len(cols) - 1 < MIN_VALID:
            return target
        standardised, next_vol = _fit_garch(resid[:, cols])

        uv = standardised[:, 0]
        u = standardised[:, 1:]
        joint = np.isfinite(u) & np.isfinite(uv)[:, None]
        keep = [j for j in range(u.shape[1]) if joint[:, j].sum() >= MIN_OBS]
        if len(keep) < MIN_VALID:
            return target
        rho = _dcc_correlation(u[:, keep], uv, joint[:, keep])
        covariance = rho * next_vol[1:][keep] * next_vol[0]

        scores = {
            ETFS[cols[j + 1] - 1]: float(c)
            for j, c in zip(keep, covariance)
            if np.isfinite(c)
        }
        if len(scores) < MIN_VALID:
            return target
        ranked = sorted(scores, key=lambda t: (-scores[t], ETFS.index(t)))
        leg = len(ranked) // 3
        for ticker in ranked[:leg]:
            target[ticker] = 1.0 / leg
        for ticker in ranked[-leg:]:
            target[ticker] = -1.0 / leg
        return target
