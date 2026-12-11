"""3D Mean-Variance-Disagreement optimisation on S&P 500 stocks.

Paper: Khmarskyi, V. (2026), "3D Portfolio Optimization: Jointly Optimizing
Return, Risk, and Disagreement", SSRN Working Paper. doi:10.2139/ssrn.7687901

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date.
   Keep only stocks with a valid adjusted close on every one of the last 253
   sessions (no missing values in that window).
2. Compute an equal-weighted market return series as the cross-sectional mean
   of the eligible stocks' daily simple returns over the last 252 sessions.
3. Compute six price-based anomaly characteristics per stock, where t is the
   decision date. (1) Momentum: close at t-21 / close at t-252 - 1 (higher is
   better). (2) 52-week high: close at t / max close over the last 252 sessions
   (higher is better). (3) Short-term reversal: close at t / close at t-21 - 1
   (lower is better). (4) Idiosyncratic volatility: std of the residuals of an
   OLS regression (with intercept) of the stock's last 63 daily returns on the
   market return (lower is better). (5) MAX: largest daily return over the last
   21 sessions (lower is better). (6) Beta: OLS slope of the stock's last 252
   daily returns on the market return (lower is better).
4. Turn each characteristic into a signal in [-1, 1]: average-rank percentile
   pct = (rank - 0.5) / N, s = 2*pct - 1, oriented so +1 is most favourable
   (rank the negated characteristic for 'lower is better').
5. Theme weights w_k: momentum 1/6, 52-week high 1/6, reversal 1/3, IVOL 1/9,
   MAX 1/9, beta 1/9 (sum to 1).
6. mu_i = sum_k w_k s_ik; D_ij = sum_k w_k (s_ik - mu_i)(s_jk - mu_j).
7. Sigma = 0.5*S + 0.5*diag(S), S the sample covariance of the last 252 daily
   simple returns.
8. Sigma_n = Sigma / mean(diag(Sigma)), D_n = D / mean(diag(D)).
9. Maximise w'mu - 1.0 w'Sigma_n w - 1.0 w'D_n w s.t. w_i >= 0, sum w = 1,
   w_i <= 0.05.
10. Projected gradient ascent from equal weights, 500 iterations, gradient
    g = mu - 2 Sigma_n w - 2 D_n w, step eta = 0.5 / (2 * lambda_max(Sigma_n + D_n)),
    projecting onto the capped simplex after each step.
11. Hold the resulting weights (fully invested, long-only) until next month-end.

Implementation notes
* "Valid adjusted close" = finite and positive on all of the last 253 rows.
  If the window holds fewer than 253 rows or no stock is eligible, hold nothing.
* t-21 is row -22 and t-252 is row -253 of the 253-row window. The 52-week
  high uses the last 252 closes (rows -252..-1).
* OLS in closed form: beta = cov(r, m) / var(m); residual std uses ddof=1.
  A zero market variance (degenerate) gives beta 0 and residual = demeaned r.
* Sample covariance uses ddof=1. If mean(diag(D)) is 0 the D term is skipped.
* Capped-simplex projection: bisection (100 iterations) for tau with
  sum(clip(v - tau, 0, cap)) = 1. With fewer than 20 eligible stocks the 5%
  cap is infeasible and is raised to 1/N.
* Final weights below 1e-6 are set to 0 and the rest renormalised to sum to 1.
* Columns are sorted by ticker for deterministic ordering. The forced first
  decision (not a month-end) is treated like any other decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 253          # closes needed (252 returns)
RET_WINDOW = 252
IVOL_WINDOW = 63
MAX_WINDOW = 21
SKIP = 21
CAP = 0.05
MIN_N_FOR_CAP = 20
RISK_AVERSION = 1.0
DISAGREE_AVERSION = 1.0
N_ITER = 500
BISECT_ITER = 100
MIN_WEIGHT = 1e-6
# Order: momentum, 52w high, reversal, ivol, max, beta
SIGNAL_WEIGHTS = np.array([1 / 6, 1 / 6, 1 / 3, 1 / 9, 1 / 9, 1 / 9])
HIGHER_IS_BETTER = [True, True, False, False, False, False]


def _signal(x: np.ndarray, higher_better: bool) -> np.ndarray:
    vals = x if higher_better else -x
    ranks = pd.Series(vals).rank(method="average").to_numpy(dtype=float)
    pct = (ranks - 0.5) / len(vals)
    return 2.0 * pct - 1.0


def _project(v: np.ndarray, cap: float) -> np.ndarray:
    lo = float(v.min()) - cap
    hi = float(v.max())
    for _ in range(BISECT_ITER):
        tau = 0.5 * (lo + hi)
        if np.clip(v - tau, 0.0, cap).sum() > 1.0:
            lo = tau
        else:
            hi = tau
    return np.clip(v - 0.5 * (lo + hi), 0.0, cap)


def _ols(r: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Slopes and residual std (ddof=1) of each column of r on m."""
    mc = m - m.mean()
    rc = r - r.mean(axis=0)
    var_m = float((mc ** 2).sum())
    beta = (mc @ rc) / var_m if var_m > 0.0 else np.zeros(r.shape[1])
    resid = rc - np.outer(mc, beta)
    return beta, resid.std(axis=0, ddof=1)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}
        window = prices.iloc[-WINDOW:]
        window = window[sorted(window.columns)]
        valid = (window.notna() & (window > 0)).all(axis=0)
        closes = window.loc[:, valid].to_numpy(dtype=float)
        tickers = list(window.columns[valid.to_numpy()])
        n = len(tickers)
        if n == 0:
            return {}

        rets = closes[1:] / closes[:-1] - 1.0          # 252 x n
        mkt = rets.mean(axis=1)

        momentum = closes[-1 - SKIP] / closes[0] - 1.0
        high52 = closes[-1] / closes[-RET_WINDOW:].max(axis=0)
        reversal = closes[-1] / closes[-1 - SKIP] - 1.0
        _, ivol = _ols(rets[-IVOL_WINDOW:], mkt[-IVOL_WINDOW:])
        max_ret = rets[-MAX_WINDOW:].max(axis=0)
        beta, _ = _ols(rets, mkt)

        chars = [momentum, high52, reversal, ivol, max_ret, beta]
        s = np.column_stack(
            [_signal(c, hb) for c, hb in zip(chars, HIGHER_IS_BETTER)]
        )                                                # n x 6
        mu = s @ SIGNAL_WEIGHTS
        dev = s - mu[:, None]
        d_mat = (dev * SIGNAL_WEIGHTS) @ dev.T

        cov = np.atleast_2d(np.cov(rets, rowvar=False, ddof=1))
        sigma = 0.5 * cov + 0.5 * np.diag(np.diag(cov))

        sig_scale = float(np.mean(np.diag(sigma)))
        sigma_n = sigma / sig_scale if sig_scale > 0.0 else np.zeros_like(sigma)
        d_scale = float(np.mean(np.diag(d_mat)))
        d_n = d_mat / d_scale if d_scale > 0.0 else np.zeros_like(d_mat)

        penalty = RISK_AVERSION * sigma_n + DISAGREE_AVERSION * d_n
        penalty = 0.5 * (penalty + penalty.T)
        lam = float(np.linalg.eigvalsh(sigma_n + d_n)[-1])
        eta = 0.5 / (2.0 * lam) if lam > 0.0 else 1.0

        cap = CAP if n >= MIN_N_FOR_CAP else 1.0 / n
        w = np.full(n, 1.0 / n)
        for _ in range(N_ITER):
            grad = mu - 2.0 * (penalty @ w)
            w = _project(w + eta * grad, cap)

        w = np.where(w < MIN_WEIGHT, 0.0, w)
        total = float(w.sum())
        if total <= 0.0 or not np.isfinite(total):
            return {}
        w = w / total
        return {t: float(x) for t, x in zip(tickers, w) if x > 0.0}
