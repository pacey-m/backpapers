"""Gated Payoff-Weighted Net Profit Maximization (G-PWNPM) on developed-country ETFs.

Paper: Xie, G. C., Lin, A. Q. and Ching, W. K. (2026), "Gated Payoff-Weighted
Net Profit Maximization For Online Portfolio Selection With Transaction Costs",
arXiv:2611.29552.

Rules (meta.json "rules"):
1. Universe: the 22 ETFs listed. Each day, take the closes of the last
   L = min(available sessions, 700) sessions, forward-filling isolated gaps.
   Compute price relatives r_t,i = P_t,i / P_t-1,i for t = 1..T, with T = L - 1.
   The whole algorithm below is replayed from scratch over this window on every
   decision date.
2. Constants: cost rate c = 0.001. Expert grid A = {0.05, 0.10, ..., 0.95}
   (19 decay factors). rho_v = rho_M = 0.98. Gate calibration starts with the
   return of period t0 = 21. Gate weights are used for trading from period tg = 102.
3. Variance proxy (shared by all experts): set v after period 6 to the mean of
   (log r)^2 over periods 1-6, with a floor of 1e-12. After each later period t,
   update v_i <- 0.98 * v_i + 0.02 * (log r_t,i)^2, floor 1e-12.
4. Background forecast of expert alpha for period t: f_t,i = 1 for t <= 6. For
   t >= 7, compute y_t,i = f_t-1,i / r_t-1,i and then
   f_t,i = alpha + (1 - alpha) * y_t,i.
5. Gate weight of expert alpha for period t: w_t,i = M1_i / (M1_i + M0_i) if
   t >= 102, else w = 1. Shrunk forecast: fhat_t,i = 1 + w_t,i * (f_t,i - 1).
   Soft counts start at M1 = M0 = 1 for every expert and asset.
6. Expert portfolio for period t (NPM rule): for t <= 6, use equal weights 1/n.
   Otherwise, let j* be the asset with the largest fhat (lowest index on ties)
   and S = {i != j*: fhat_j* - fhat_i > c}. Set b_i = 0 for i in S, b_i = h_i for
   the other assets except j*, and b_j* = h_j* + sum of h_i over S. Here h is the
   expert's pre-trade (drifted) weight vector, initialised to 1/n.
7. After observing r_t, update each expert: its wealth
   S_alpha <- S_alpha * (b . r_t - (c/2) * sum|b - h|), starting from S_alpha = 1.
   Its pre-trade weights become h <- b * r_t / (b . r_t).
8. Gate update for each expert, done after observing r_t when t >= 21 and before
   updating v: x = log r_t,i and d = log f_t,i (the unshrunk background
   forecast). Compute u = (d * (x + v_i/2) - d^2/2) / v_i, with pi = M1/(M1+M0)
   and z = pi * e^u / (pi * e^u + 1 - pi). Then M1 <- 0.98 * M1 + z and
   M0 <- 0.98 * M0 + (1 - z).
9. Fund: the target for the next period T+1 is b = sum over alpha of
   lambda_alpha * b_alpha, with lambda_alpha = S_alpha / sum S using expert
   wealth after period T. Each b_alpha is computed by the NPM rule from the
   expert's forecasts for period T+1, its gate weights and its current h.
10. Return these long-only weights, which sum to 1, as the target, every trading
    day. There is no cash, leverage or short position.

Implementation notes
* Arrays are vectorised over experts (19) and assets (22). Periods are indexed
  from 1 as in the paper: period t uses r_t = rel[t - 1].
* Gaps are forward-filled; any leading rows still missing a price are dropped
  (the engine normally supplies complete prices, so this rarely matters).
* Expert wealth is tracked in logs (mathematically identical, avoids underflow);
  lambda is the normalised exp of log wealth. u is clipped to [-50, 50] before
  exponentiating.
* If fewer than 2 rows are available the target is equal weight (rule 6, t <= 6).
* The final weights are clipped at 0 and renormalised for floating-point error.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_WINDOW = 700
COST = 0.001
ALPHAS = np.round(np.arange(1, 20) * 0.05, 2)
RHO_V = 0.98
RHO_M = 0.98
WARMUP = 6
GATE_START = 21
GATE_TRADE = 102
V_FLOOR = 1e-12
U_CLIP = 50.0


def _npm(fhat: np.ndarray, h: np.ndarray) -> np.ndarray:
    """NPM rule per expert (rows): move sold weight into the top-forecast asset."""
    rows = np.arange(fhat.shape[0])
    jstar = np.argmax(fhat, axis=1)  # first maximum = lowest index on ties
    top = fhat[rows, jstar]
    sell = (top[:, None] - fhat) > COST
    b = np.where(sell, 0.0, h)
    b[rows, jstar] = h[rows, jstar] + (h * sell).sum(axis=1)
    return b


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWA", "EWO", "EWK", "EWC", "EDEN", "EFNL", "EWQ", "EWG", "EWH",
        "EIRL", "EIS", "EWI", "EWJ", "EWN", "ENZL", "ENOR", "EWS", "EWP", "EWD",
        "EWL", "EWU",
    ]
    rebalance = "D"
    lookback = MAX_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n = len(self.universe)
        px = prices[self.universe].iloc[-MAX_WINDOW:].ffill().dropna()
        equal = {t: 1.0 / n for t in self.universe}
        if len(px) < 2:
            return equal

        rel = (px.to_numpy(dtype=float)[1:] / px.to_numpy(dtype=float)[:-1])
        T = rel.shape[0]
        k = len(ALPHAS)
        a = ALPHAS[:, None]

        f = np.ones((k, n))
        h = np.full((k, n), 1.0 / n)
        m1 = np.ones((k, n))
        m0 = np.ones((k, n))
        log_s = np.zeros(k)
        v = np.full(n, V_FLOOR)
        equal_b = np.full((k, n), 1.0 / n)

        for t in range(1, T + 1):
            if t > WARMUP:
                f = a + (1.0 - a) * (f / rel[t - 2][None, :])
            if t <= WARMUP:
                b = equal_b
            else:
                w = m1 / (m1 + m0) if t >= GATE_TRADE else 1.0
                b = _npm(1.0 + w * (f - 1.0), h)

            r = rel[t - 1]
            gross = b @ r
            factor = gross - (COST / 2.0) * np.abs(b - h).sum(axis=1)
            log_s = log_s + np.log(np.maximum(factor, 1e-300))
            h = b * r[None, :] / gross[:, None]

            x = np.log(r)
            if t >= GATE_START:
                d = np.log(f)
                u = np.clip((d * (x + v / 2.0) - d * d / 2.0) / v, -U_CLIP, U_CLIP)
                pi = m1 / (m1 + m0)
                pe = pi * np.exp(u)
                z = pe / (pe + 1.0 - pi)
                m1 = RHO_M * m1 + z
                m0 = RHO_M * m0 + (1.0 - z)
            if t == WARMUP:
                v = np.maximum(np.mean(np.log(rel[:WARMUP]) ** 2, axis=0), V_FLOOR)
            elif t > WARMUP:
                v = np.maximum(RHO_V * v + (1.0 - RHO_V) * x * x, V_FLOOR)

        nxt = T + 1
        if nxt <= WARMUP:
            b_next = equal_b
        else:
            f = a + (1.0 - a) * (f / rel[T - 1][None, :])
            w = m1 / (m1 + m0) if nxt >= GATE_TRADE else 1.0
            b_next = _npm(1.0 + w * (f - 1.0), h)

        lam = np.exp(log_s - log_s.max())
        lam = lam / lam.sum()
        target = np.clip(lam @ b_next, 0.0, None)
        total = target.sum()
        if not np.isfinite(total) or total <= 0.0:
            return equal
        target = target / total
        return {t: float(target[i]) for i, t in enumerate(self.universe)}
