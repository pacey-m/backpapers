"""Black-Litterman sector rotation with technical-indicator views.

Paper: Shin, S., Jeon, E., Park, S. and Roh, S. (2026), "AI-generated Investor
Views and Portfolio Performance: Evidence from Black-litterman Optimization",
SSRN working paper. doi:10.2139/ssrn.7691358

Rules (meta.json "rules"):
1. Universe: the 10 sector ETFs. The benchmark and prior weights w_eq are equal
   weights of 10% each (a stand-in for market-cap weights).
2. At each month-end, estimate the covariance matrix Sigma from the last 252
   daily returns, annualised (multiply by 252).
3. Prior equilibrium returns: pi = delta * Sigma * w_eq with delta = 2.5.
4. Technical score per sector: the average of the cross-sectional z-scores of
   three indicators. (1) The 63-session return. (2) The close divided by its
   50-session simple moving average, minus 1. (3) The 14-day RSI (simple
   average of gains and losses) minus 50.
5. Rank sectors by score. Build 3 relative views: rank 1 outperforms rank 10,
   rank 2 outperforms rank 9, rank 3 outperforms rank 8. Each view has expected
   excess return Q = 2% annualised. P has +1 on the stronger sector and -1 on
   the weaker one.
6. View uncertainty: Omega = diag(P * (tau * Sigma) * P'), with tau = 0.05.
7. Posterior mean: mu = pi + tau*Sigma*P' * (P*tau*Sigma*P' + Omega)^-1 * (Q - P*pi).
8. Raw weights: w = inverse(delta * Sigma) * mu. Set negative weights to 0, cap
   each weight at 30%, and renormalise so the weights sum to 1 (repeat the
   cap-and-renormalise step until no weight exceeds 30%).
9. Hold the weights until the next month-end. The portfolio is fully invested
   in sector ETFs, so it is never out of the market.

Implementation notes
* Matrix inverses use the Moore-Penrose pseudo-inverse (np.linalg.pinv).
* Sigma uses the sample covariance (ddof=1) of the last 252 simple daily
  returns. Cross-sectional z-scores use the population standard deviation
  (ddof=0); an indicator with zero dispersion contributes z = 0.
* RSI(14): average gain A and average loss B over the last 14 daily close
  changes; RSI = 100 - 100 / (1 + A/B), and 100 when B = 0 (50 if both are 0).
* Score ties are broken by ticker order in ``universe``.
* Cap-and-renormalise: after removing negatives, weights are scaled to sum to
  1; then, for at most 10 iterations, every weight above 30% is fixed at 30%
  and the remainder (1 - 0.3 x number capped) is shared pro rata among the
  uncapped positive weights. If fewer than 4 sectors have positive weight,
  the sum cannot reach 1 under the cap and the remainder stays in cash. If no
  raw weight is positive, the portfolio holds equal weights.
* With fewer than 253 sessions of history (or any missing price), the
  portfolio holds equal weights.
* The engine's forced first decision is not a month-end; the latest close is
  used as the month-end close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COV_WINDOW = 252
DELTA = 2.5
TAU = 0.05
VIEW_Q = 0.02
N_VIEWS = 3
MOM_WINDOW = 63
SMA_WINDOW = 50
RSI_WINDOW = 14
CAP = 0.30
MAX_ITER = 10


def _zscore(x: np.ndarray) -> np.ndarray:
    sd = float(np.std(x))
    if not np.isfinite(sd) or sd <= 0.0:
        return np.zeros_like(x)
    return (x - float(np.mean(x))) / sd


def _rsi(closes: pd.DataFrame) -> np.ndarray:
    diff = closes.diff().iloc[-RSI_WINDOW:].to_numpy()
    gain = np.clip(diff, 0.0, None).mean(axis=0)
    loss = np.clip(-diff, 0.0, None).mean(axis=0)
    out = np.empty(len(gain))
    for i in range(len(gain)):
        if loss[i] > 0.0:
            out[i] = 100.0 - 100.0 / (1.0 + gain[i] / loss[i])
        elif gain[i] > 0.0:
            out[i] = 100.0
        else:
            out[i] = 50.0
    return out


def _cap_and_renormalise(w: np.ndarray) -> np.ndarray:
    w = np.clip(w, 0.0, None)
    total = float(w.sum())
    if total <= 0.0:
        return np.full(len(w), 1.0 / len(w))
    w = w / total
    capped = np.zeros(len(w), dtype=bool)
    for _ in range(MAX_ITER):
        over = (w > CAP + 1e-12) & ~capped
        if not over.any():
            break
        capped = capped | over
        w = np.where(capped, CAP, w)
        free = ~capped & (w > 0.0)
        free_sum = float(w[free].sum())
        room = 1.0 - CAP * float(capped.sum())
        if free_sum <= 0.0 or room <= 0.0:
            break
        w = np.where(free, w * room / free_sum, w)
    return np.minimum(w, CAP)


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        tickers = list(self.universe)
        n = len(tickers)
        px = prices[tickers]
        if len(px) < COV_WINDOW + 1 or px.iloc[-(COV_WINDOW + 1):].isna().any().any():
            return {t: 1.0 / n for t in tickers}

        rets = px.pct_change().iloc[-COV_WINDOW:].to_numpy()
        sigma = np.cov(rets, rowvar=False, ddof=1) * 252.0
        w_eq = np.full(n, 1.0 / n)
        pi = DELTA * sigma @ w_eq

        close = px.iloc[-1].to_numpy()
        mom = close / px.iloc[-(MOM_WINDOW + 1)].to_numpy() - 1.0
        sma_gap = close / px.iloc[-SMA_WINDOW:].mean().to_numpy() - 1.0
        rsi = _rsi(px) - 50.0
        score = (_zscore(mom) + _zscore(sma_gap) + _zscore(rsi)) / 3.0

        order = sorted(range(n), key=lambda i: (-score[i], i))
        P = np.zeros((N_VIEWS, n))
        for k in range(N_VIEWS):
            P[k, order[k]] = 1.0
            P[k, order[n - 1 - k]] = -1.0
        Q = np.full(N_VIEWS, VIEW_Q)

        tau_sigma = TAU * sigma
        view_cov = P @ tau_sigma @ P.T
        omega = np.diag(np.diag(view_cov))
        mu = pi + tau_sigma @ P.T @ np.linalg.pinv(view_cov + omega) @ (Q - P @ pi)

        raw = np.linalg.pinv(DELTA * sigma) @ mu
        if not np.all(np.isfinite(raw)):
            return {t: 1.0 / n for t in tickers}
        w = _cap_and_renormalise(raw)
        return {t: float(w[i]) for i, t in enumerate(tickers)}
