"""Residual-momentum group rotation with regime and volatility overlays.

Paper: Chan, J. and Lee, K. (2026), "QuantCortex: Auditing Financial ML
Backtests with Evaluation Contracts and Executable Checks", arXiv:2611.39297.

Rules (meta.json "rules"):
1. Universe and groups: Growth = {QQQ, VGT}, Defensive = {GLD, TLT}, Core =
   {SPY, VIG}. QQQ is the benchmark for every signal. Daily returns are simple
   close-to-close returns of adjusted closes.
2. Decide at the last session of each week. Require at least 274 sessions of
   history; before that, hold all cash.
3. Group ranking: for each group, the daily group return is the equal-weighted
   average of its members' daily returns. Over the last 126 sessions, the
   active return is group return minus QQQ return. The information ratio is
   mean(active) / sample std(active) * sqrt(252); if std is zero, IR = 0. Keep
   the two groups with the highest IR, breaking ties alphabetically by group
   name. Only members of the two kept groups are eligible.
4. Residual-momentum score for each eligible asset: let t be the decision
   session. The estimation window is the 126 sessions from t-272 to t-147; the
   scoring window is the next 126 sessions, from t-146 to t-21. The 20 most
   recent sessions (t-20 to t) are not used.
5. Estimation step: regress the asset's daily return on QQQ's daily return by
   OLS with an intercept over the estimation window, giving alpha and beta.
6. Scoring step: in the scoring window, the residual is
   r_asset - alpha - beta * r_QQQ. The score is the sum of the 126 residuals.
   QQQ's own score is set to exactly 0. If the regression cannot be estimated
   (zero QQQ variance), use the asset's simple return over t-146 to t-21.
7. Base weights: assets with a strictly positive score get weights proportional
   to their scores, summing to 1. Cap each weight at 0.60. Redistribute the
   excess pro rata to uncapped positive-score assets, repeating until no weight
   exceeds 0.60. If no asset can absorb the excess, it stays in cash. If no
   eligible asset has a positive score, hold all cash.
8. Regime overlay, feature data: features for each of the last 504 sessions (or
   all sessions where they exist, if fewer). Feature 1 is QQQ's daily log
   return. Feature 2 is QQQ's 20-session rolling sample std of daily log
   returns times sqrt(252). Standardise each feature by its mean and std over
   the fitting sample.
9. Regime overlay, model fit: 3-component Gaussian mixture, full covariance, EM
   for at most 100 iterations, 1e-5 added to each covariance diagonal.
   Deterministic initialisation from terciles of feature 2 (means,
   covariances, equal mixing weights). Stop early if the log-likelihood changes
   by less than 1e-6.
10. Regime overlay, exposure: classify the latest observation into the
    component with the highest posterior. Order components by their mean of
    feature 2: lowest 1.0, middle 0.5, highest 0.0.
11. Volatility multiplier: sigma = QQQ's 21-session annualised realised vol in
    percent (sample std of daily simple returns * sqrt(252) * 100).
    Multiplier = clip(20 / sigma, 0.3, 1.0); 1.0 if sigma is zero.
12. Final weight = base weight * regime exposure * volatility multiplier.
    Long-only, sum at most 1, remainder in cash. Fully rebalanced every week.

Implementation notes
* With the daily-return array ending at t (index -1), the scoring window is
  returns[-147:-21] and the estimation window returns[-273:-147] (126 each),
  which needs 274 prices. The fallback simple return compounds the scoring
  window's daily returns (= P[t-21] / P[t-147] - 1).
* The group IR uses the last 126 daily returns, including session t.
* Standardisation uses the population std (ddof=0) over the fitting sample; if
  a feature's std is zero the fit is treated as failed.
* EM: log-sum-exp posteriors; 1e-5 * I is added to every covariance (initial
  and after each M-step). If a component's effective count drops below 2, EM
  stops and keeps the last valid parameters. If the fit fails (singular
  matrix, non-finite values) or fewer than 60 feature rows exist, regime
  exposure = 1.0. Terciles are the three near-equal blocks of observations
  sorted by feature 2 (stable sort); initial covariances are the ML
  covariances of each block.
* lookback = 530 sessions: 529 log returns give 510 rolling-vol rows, enough
  for the 504-session fitting sample and the 274-session residual windows.
* Weights for all six tickers are returned every week, zeros included.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BENCH = "QQQ"
GROUPS = {
    "Core": ["SPY", "VIG"],
    "Defensive": ["GLD", "TLT"],
    "Growth": ["QQQ", "VGT"],
}
MIN_HISTORY = 274
IR_WINDOW = 126
EST_SLICE = slice(-273, -147)
SCORE_SLICE = slice(-147, -21)
N_KEEP_GROUPS = 2
CAP = 0.60

GMM_WINDOW = 504
GMM_VOL_WINDOW = 20
GMM_MIN_ROWS = 60
GMM_K = 3
GMM_MAX_ITER = 100
GMM_REG = 1e-5
GMM_TOL = 1e-6
GMM_MIN_NK = 2.0
REGIME_EXPOSURE = [1.0, 0.5, 0.0]

VOL_WINDOW = 21
VOL_TARGET_PCT = 20.0
MULT_MIN = 0.3
MULT_MAX = 1.0


def _cap_weights(w: dict[str, float]) -> dict[str, float]:
    """Cap at CAP, redistributing the excess pro rata to uncapped positive weights."""
    w = dict(w)
    capped: set[str] = set()
    while True:
        over = [k for k in w if w[k] > CAP + 1e-12]
        if not over:
            break
        excess = sum(w[k] - CAP for k in over)
        for k in over:
            w[k] = CAP
            capped.add(k)
        free = [k for k in w if k not in capped and w[k] > 0.0]
        if not free:
            break  # excess stays in cash
        total = sum(w[k] for k in free)
        for k in free:
            w[k] += excess * w[k] / total
    return w


def _estep(x: np.ndarray, pi: np.ndarray, mu: np.ndarray, cov: np.ndarray):
    n, d = x.shape
    log_p = np.empty((n, GMM_K))
    for k in range(GMM_K):
        sign, logdet = np.linalg.slogdet(cov[k])
        if sign <= 0 or not np.isfinite(logdet):
            raise np.linalg.LinAlgError("covariance not positive definite")
        diff = x - mu[k]
        sol = np.linalg.solve(cov[k], diff.T)
        mahal = np.sum(diff.T * sol, axis=0)
        log_p[:, k] = math.log(pi[k]) - 0.5 * (d * math.log(2.0 * math.pi) + logdet + mahal)
    m = log_p.max(axis=1, keepdims=True)
    lse = m[:, 0] + np.log(np.exp(log_p - m).sum(axis=1))
    resp = np.exp(log_p - lse[:, None])
    ll = float(lse.sum())
    if not (np.isfinite(ll) and np.all(np.isfinite(resp))):
        raise np.linalg.LinAlgError("non-finite likelihood")
    return ll, resp


def _regime_exposure(qqq: np.ndarray) -> float:
    lr = np.diff(np.log(qqq))
    vol = pd.Series(lr).rolling(GMM_VOL_WINDOW).std(ddof=1).to_numpy() * math.sqrt(252.0)
    feats = np.column_stack([lr, vol])
    feats = feats[np.all(np.isfinite(feats), axis=1)][-GMM_WINDOW:]
    if len(feats) < GMM_MIN_ROWS:
        return 1.0
    sd = feats.std(axis=0)
    if np.any(sd <= 0.0):
        return 1.0
    x = (feats - feats.mean(axis=0)) / sd
    n, d = x.shape
    eye = np.eye(d)

    order = np.argsort(x[:, 1], kind="mergesort")
    blocks = np.array_split(order, GMM_K)
    pi = np.full(GMM_K, 1.0 / GMM_K)
    mu = np.array([x[b].mean(axis=0) for b in blocks])
    cov = np.array([np.cov(x[b].T, bias=True) + GMM_REG * eye for b in blocks])

    try:
        prev_ll = None
        for _ in range(GMM_MAX_ITER):
            ll, resp = _estep(x, pi, mu, cov)
            if prev_ll is not None and abs(ll - prev_ll) < GMM_TOL:
                break
            prev_ll = ll
            nk = resp.sum(axis=0)
            if np.any(nk < GMM_MIN_NK):
                break  # component collapsed: keep last valid parameters
            new_pi = nk / n
            new_mu = (resp.T @ x) / nk[:, None]
            new_cov = np.empty_like(cov)
            for k in range(GMM_K):
                diff = x - new_mu[k]
                new_cov[k] = (resp[:, k][:, None] * diff).T @ diff / nk[k] + GMM_REG * eye
            pi, mu, cov = new_pi, new_mu, new_cov
        _, resp = _estep(x, pi, mu, cov)
    except np.linalg.LinAlgError:
        return 1.0

    comp = int(np.argmax(resp[-1]))
    vol_rank = list(np.argsort(mu[:, 1], kind="mergesort"))
    return REGIME_EXPOSURE[vol_rank.index(comp)]


class Strategy(BaseStrategy):
    universe = ["QQQ", "VGT", "GLD", "TLT", "SPY", "VIG"]
    rebalance = "W"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < MIN_HISTORY:
            return out

        px = prices[self.universe].to_numpy(dtype=float)
        rets = px[1:] / px[:-1] - 1.0
        col = {t: i for i, t in enumerate(self.universe)}
        r_q = rets[:, col[BENCH]]

        # Group ranking by information ratio against QQQ.
        irs = []
        for name, members in GROUPS.items():
            g = rets[-IR_WINDOW:, [col[m] for m in members]].mean(axis=1)
            active = g - r_q[-IR_WINDOW:]
            sd = float(np.std(active, ddof=1))
            ir = float(np.mean(active)) / sd * math.sqrt(252.0) if sd > 0.0 else 0.0
            irs.append((-ir, name))
        kept = [name for _, name in sorted(irs)[:N_KEEP_GROUPS]]
        eligible = [t for name in kept for t in GROUPS[name]]

        # Residual-momentum scores.
        x_est, x_sc = r_q[EST_SLICE], r_q[SCORE_SLICE]
        x_dev = x_est - x_est.mean()
        var_x = float(np.sum(x_dev ** 2))
        scores: dict[str, float] = {}
        for t in eligible:
            if t == BENCH:
                scores[t] = 0.0
                continue
            y_est, y_sc = rets[EST_SLICE, col[t]], rets[SCORE_SLICE, col[t]]
            if var_x > 0.0:
                beta = float(np.sum(x_dev * (y_est - y_est.mean()))) / var_x
                alpha = float(y_est.mean()) - beta * float(x_est.mean())
                scores[t] = float(np.sum(y_sc - alpha - beta * x_sc))
            else:
                scores[t] = float(np.prod(1.0 + y_sc) - 1.0)

        positive = {t: s for t, s in scores.items() if np.isfinite(s) and s > 0.0}
        if not positive:
            return out
        total = sum(positive.values())
        base = _cap_weights({t: s / total for t, s in positive.items()})

        # Overlays.
        regime = _regime_exposure(px[:, col[BENCH]])
        sigma = float(np.std(r_q[-VOL_WINDOW:], ddof=1)) * math.sqrt(252.0) * 100.0
        mult = min(max(VOL_TARGET_PCT / sigma, MULT_MIN), MULT_MAX) if sigma > 0.0 else 1.0

        for t, w in base.items():
            out[t] = float(w * regime * mult)
        return out
