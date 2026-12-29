"""Sharpe-maximising long-short VIX futures allocation from a component volatility model.

Paper: Mencía, J. and Sentana, E. (2018), "Volatility-Related Exchange Traded
Assets: An Econometric Investigation", Journal of Business and Economic
Statistics. doi:10.1080/07350015.2016.1216852

Rules (meta.json "rules"):
1. Trade two assets every session: VIXY stands for the short-term VIX futures
   index (S) and VIXM for the mid-term index (M). ^VIX closes are the signal V_t
   and have weight 0. Use all sessions in the history window where ^VIX, VIXY
   and VIXM all have a close. If there are fewer than 250, hold no position.
2. Use fixed model parameters, the paper's GSNP(2) estimates: alpha=0.666,
   beta=0.282, omega=0.025, rho=0.998, phi=0.224, Delta=5.386, nu=115.187,
   theta1=0.019, theta2=3.137, SDF risk-premium parameter a=-0.248,
   sigma_S=0.019, sigma_M=0.012, correlation=0.689, rho_f=0.990. They are not
   re-estimated (our choice).
3. Filter the VIX with a component multiplicative error model on
   X_t = V_t - Delta. The conditional mean is mu_t = q_t + s_t, and
   u_t = X_t - mu_t. Update q_{t+1} = omega + rho*q_t + phi*u_t and
   s_{t+1} = (alpha+beta)*s_t + alpha*u_t. Start at the first session of the
   window with q = omega/(1-rho) and s = 0 (our choice).
4. The VIX innovation is eps = X_t/mu_t = psi*z. z has density proportional to
   z^(nu-1)*exp(-z)*p(z)^2, with p(z) = d0 + d1*z + d2*z^2, d0 = cos(theta1),
   d1 = sin(theta1)*cos(theta2), d2 = sin(theta1)*sin(theta2). Set
   psi = 1/E[z], so that eps has mean 1.
5. Under the risk-neutral measure, z has the same form of density with
   coefficients dQ_i = d_i*(1+a*psi)^i, and psiQ = psi/(1+a*psi). Let
   k = psiQ*E_Q[z]. With A0 = (omega, 0) and
   A1 = [[rho+phi*(k-1), phi*(k-1)], [alpha*(k-1), alpha*k+beta]], the expected
   state n sessions ahead (n>=1) is obtained by starting from (q_{t+1}, s_{t+1})
   and applying y -> A0 + A1*y n-1 times. The model VIX futures price is
   F_t(n) = Delta + k*(sum of the two state components), and F_t(0) = V_t.
6. Build the two indices as S&P does. VIX futures settlement dates are 30
   calendar days before the third Friday of the following month. Let
   S0 <= t < S1 be the previous and next settlements, and S2 to S7 the later
   ones. Let w = (weekdays strictly after t and before S1) / (weekdays from S0
   inclusive to S1 exclusive). Index S holds contract S1 with quantity w and S2
   with 1-w. Index M holds S4 with w, S5 and S6 with 1 each, and S7 with 1-w. A
   contract's maturity n is the number of weekdays after t up to and including
   its settlement date (holidays ignored, our choice). The model return from t
   to the next session is m = sum(q_j*F_{t+1}(n_j-1)) / sum(q_j*F_t(n_j)) - 1,
   with contracts and quantities q_j fixed at t.
7. Track the persistent pricing error for each index over the window:
   e_t = rho_f*e_{t-1} + (r_t - m_t), starting at 0. r_t is the ETF's simple
   close-to-close return. m_t is the model return for that day from rule 6,
   evaluated at the realised VIX. The expected pricing-error contribution to the
   next return is (rho_f - 1)*e_t (our choice of how to build the error from
   returns).
8. At today's close t, integrate over the next VIX,
   V_{t+1} = Delta + mu_{t+1}*eps, with eps from the real-measure density of
   rule 4. For each value, update the state and compute m for both indices. The
   expected return vector is mean = E[m] + (rho_f-1)*e_t. The covariance is
   C = Cov(m over eps) + Sigma_f, where Sigma_f is built from sigma_S, sigma_M
   and their correlation.
9. Choose the weights (w_S, w_M) that maximise the conditional Sharpe ratio
   w'mean / sqrt(w'Cw) subject to |w_S| + |w_M| = 1: take g = inverse(C)*mean
   and w = g / (|g_S| + |g_M|). Either weight may be negative (short). Give
   VIXY w_S and VIXM w_M.
10. Recompute and rebalance to these weights every session.

Implementation notes
* lookback = 700 sessions. The filter and the pricing error are restarted at the
  first row of the window on every call.
* Expectations over z use a fixed grid of 1201 equally spaced points from
  max(1e-6, nu - 10*sqrt(nu)) to nu + 14*sqrt(nu), with normalised weights.
* "Next session" is the next row of the window. Maturities fall by exactly one
  from t to t+1, even across a holiday.
* The pricing error is zero on the first row, which has no return.
* V_t - Delta is floored at a small positive number (not expected to bind).
* If g is zero or not finite, no position is held.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ALPHA = 0.666
BETA = 0.282
OMEGA = 0.025
RHO = 0.998
PHI = 0.224
DELTA = 5.386
NU = 115.187
THETA1 = 0.019
THETA2 = 3.137
SDF_A = -0.248
SIGMA_S = 0.019
SIGMA_M = 0.012
CORRELATION = 0.689
RHO_F = 0.990

MIN_SESSIONS = 250
X_FLOOR = 1e-6
GRID_POINTS = 1201
MAX_MATURITY = 250
CONTRACTS = 7  # S1 to S7

SIGNAL = "^VIX"
ASSETS = ["VIXY", "VIXM"]  # index S, index M

COEFFS = (
    math.cos(THETA1),
    math.sin(THETA1) * math.cos(THETA2),
    math.sin(THETA1) * math.sin(THETA2),
)
SIGMA_F = np.array([
    [SIGMA_S ** 2, CORRELATION * SIGMA_S * SIGMA_M],
    [CORRELATION * SIGMA_S * SIGMA_M, SIGMA_M ** 2],
])

Z_GRID = np.linspace(
    max(1e-6, NU - 10.0 * math.sqrt(NU)), NU + 14.0 * math.sqrt(NU), GRID_POINTS
)


def _probabilities(d0: float, d1: float, d2: float) -> np.ndarray:
    """Normalised grid weights of the density z^(nu-1) exp(-z) p(z)^2."""
    log_kernel = (NU - 1.0) * np.log(Z_GRID) - Z_GRID
    kernel = np.exp(log_kernel - log_kernel.max())
    mass = kernel * (d0 + d1 * Z_GRID + d2 * Z_GRID ** 2) ** 2
    return mass / mass.sum()


# Real measure
PROB = _probabilities(*COEFFS)
PSI = 1.0 / float(PROB @ Z_GRID)
EPS_GRID = PSI * Z_GRID

# Risk-neutral measure
SCALE_Q = 1.0 + SDF_A * PSI
PROB_Q = _probabilities(COEFFS[0], COEFFS[1] * SCALE_Q, COEFFS[2] * SCALE_Q ** 2)
K = (PSI / SCALE_Q) * float(PROB_Q @ Z_GRID)


def _term_structure() -> tuple[np.ndarray, np.ndarray]:
    """Loadings G[n] and constants H[n] of the summed expected state n sessions ahead."""
    a0 = np.array([OMEGA, 0.0])
    a1 = np.array([
        [RHO + PHI * (K - 1.0), PHI * (K - 1.0)],
        [ALPHA * (K - 1.0), ALPHA * K + BETA],
    ])
    loadings = np.zeros((MAX_MATURITY + 1, 2))
    constants = np.zeros(MAX_MATURITY + 1)
    power = np.eye(2)
    offset = np.zeros(2)
    for n in range(1, MAX_MATURITY + 1):
        loadings[n] = power.sum(axis=0)
        constants[n] = offset.sum()
        power = a1 @ power
        offset = a0 + a1 @ offset
    return loadings, constants


LOADINGS, CONSTANTS = _term_structure()


def _update(q, s, u):
    """One step of the two-component recursion (scalars or arrays)."""
    return OMEGA + RHO * q + PHI * u, (ALPHA + BETA) * s + ALPHA * u


def _futures(n: np.ndarray, q: np.ndarray, s: np.ndarray, vix: np.ndarray) -> np.ndarray:
    """Model futures prices: one row per state, one column per contract."""
    model = DELTA + K * (
        LOADINGS[n, 0] * q[:, None] + LOADINGS[n, 1] * s[:, None] + CONSTANTS[n]
    )
    return np.where(n == 0, vix[:, None], model)


def _settlements(first: pd.Timestamp, last: pd.Timestamp) -> np.ndarray:
    """VIX futures settlement dates around the window, in ascending order."""
    months = pd.period_range(first.to_period("M") - 2, last.to_period("M") + 9, freq="M")
    following = (months + 1).to_timestamp()
    to_friday = (4 - following.day_of_week) % 7
    third_friday = following + pd.to_timedelta(to_friday + 14, unit="D")
    return (third_friday - pd.Timedelta(days=30)).to_numpy().astype("datetime64[D]")


def _index_contracts(index: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    """Maturities (rows, 7) and quantities (rows, 2, 7) of the contracts held at each date."""
    dates = index.to_numpy().astype("datetime64[D]")
    settle = _settlements(index[0], index[-1])
    upcoming = np.searchsorted(settle, dates, side="right")
    one_day = np.timedelta64(1, "D")
    tomorrow = dates + one_day
    previous_settle = settle[upcoming - 1]
    next_settle = settle[upcoming]
    w = np.busday_count(tomorrow, next_settle) / np.busday_count(previous_settle, next_settle)

    contracts = settle[upcoming[:, None] + np.arange(CONTRACTS)]
    maturity = np.busday_count(tomorrow[:, None], contracts + one_day)

    quantity = np.zeros((len(dates), 2, CONTRACTS))
    quantity[:, 0, 0] = w
    quantity[:, 0, 1] = 1.0 - w
    quantity[:, 1, 3] = w
    quantity[:, 1, 4] = 1.0
    quantity[:, 1, 5] = 1.0
    quantity[:, 1, 6] = 1.0 - w
    return maturity, quantity


class Strategy(BaseStrategy):
    universe = ["VIXY", "VIXM", "^VIX"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"VIXY": 0.0, "VIXM": 0.0, "^VIX": 0.0}
        data = prices[ASSETS + [SIGNAL]].dropna()
        rows = len(data)
        if rows < MIN_SESSIONS:
            return flat

        vix = data[SIGNAL].to_numpy(dtype=float)
        closes = data[ASSETS].to_numpy(dtype=float)

        # Filter: q[i], s[i] are the state for session i; the last entry is for t+1.
        q = np.empty(rows + 1)
        s = np.empty(rows + 1)
        q[0] = OMEGA / (1.0 - RHO)
        s[0] = 0.0
        for i in range(rows):
            x = max(vix[i] - DELTA, X_FLOOR)
            q[i + 1], s[i + 1] = _update(q[i], s[i], x - q[i] - s[i])

        maturity, quantity = _index_contracts(data.index)

        # Realised model returns from session i-1 to i, contracts fixed at i-1.
        n = maturity[:-1]
        held = quantity[:-1]
        before = _futures(n, q[1:rows], s[1:rows], vix[:-1])
        after = _futures(n - 1, q[2:], s[2:], vix[1:])
        model = (
            np.einsum("rij,rj->ri", held, after) / np.einsum("rij,rj->ri", held, before) - 1.0
        )
        surprise = closes[1:] / closes[:-1] - 1.0 - model
        error = np.zeros(2)
        for step in surprise:
            error = RHO_F * error + step

        # Forecast: integrate over the next VIX.
        mu_next = q[rows] + s[rows]
        vix_next = DELTA + mu_next * EPS_GRID
        q_after, s_after = _update(q[rows], s[rows], mu_next * EPS_GRID - mu_next)
        n_now = maturity[-1:]
        held_now = quantity[-1]
        value_now = held_now @ _futures(n_now, q[rows:], s[rows:], vix[-1:])[0]
        value_next = _futures(n_now - 1, q_after, s_after, vix_next) @ held_now.T
        returns = value_next / value_now - 1.0

        expected = PROB @ returns
        centred = returns - expected
        covariance = (centred * PROB[:, None]).T @ centred + SIGMA_F
        mean = expected + (RHO_F - 1.0) * error

        g = np.linalg.solve(covariance, mean)
        gross = float(np.abs(g).sum())
        if not math.isfinite(gross) or gross <= 0.0:
            return flat
        return {"VIXY": float(g[0] / gross), "VIXM": float(g[1] / gross), "^VIX": 0.0}
