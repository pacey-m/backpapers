"""QLEAP: simulated shallow quantum classifier for next-day direction.

Paper: Weinberg, A. I. (2026), "QLEAP: A Shallow Variational Quantum Classifier
for Short-Horizon Financial Direction Prediction", SSRN 7767678.
doi:10.2139/ssrn.7767678

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM, GLD, TLT. Each ETF is handled independently and
   gets a fixed slice of 20% of NAV.
2. Features at each session t, from adjusted closes P: f1 = 1-day return
   P_t/P_{t-1} - 1; f2 = 5-day return P_t/P_{t-5} - 1; f3 = 14-session RSI
   computed with simple averages of up and down close-to-close changes,
   rescaled as (RSI - 50)/50; f4 = P_t / (20-session SMA of P ending at t) - 1.
3. Label at session t (training only): y_t = 1 if P_{t+1} > P_t, else 0. Only
   sessions t whose t+1 is on or before the decision date are used.
4. Training set: the most recent 500 sessions t with complete features and a
   known label. Standardise each feature with the training-set mean and std
   (std = 1 if it is 0). Map each standardised value z to x = 2*arctan(z).
5. Circuit, simulated exactly as a real 16-dimensional statevector: (1) start
   in |0000>; (2) RY(x_i) on qubit i, i = 0..3; (3) for each of 2 layers,
   RY(theta_{l,i}) on every qubit, then CNOTs 0->1, 1->2, 2->3, 3->0 in that
   order; (4) E = <Z> on qubit 0. 8 circuit parameters.
6. Output: p_up = sigmoid(a*E + b), a and b trainable.
7. Training: minimise mean binary cross-entropy with Adam (lr 0.05, beta1 0.9,
   beta2 0.999, eps 1e-8) for 150 iterations. Circuit gradients by the exact
   parameter-shift rule (shift pi/2); a and b analytic. theta initialised from
   numpy default_rng(0) normal with scale 0.1; a = 1, b = 0.
8. Refit each ETF's model on the first decision date of each calendar month
   (and on the first decision date overall). Between refits, keep that month's
   parameters and standardisation means and stds.
9. Every session: compute today's features, standardise them with the stored
   means and stds, evaluate p_up. Target weight +0.20 if p_up > 0.5, otherwise
   -0.20. Positions are held until the next session's decision.

Implementation notes
* Strategies may keep no state between calls, so "keep that month's model" is
  reproduced by refitting, on every call, exactly the model that was fitted on
  the first session of the current month: training data are cut at that
  session (labels up to and including it), and the result depends only on that
  data because every fit starts from the same fixed initialisation. The output
  is identical to fitting once a month and caching. One small deviation: the
  engine's forced first decision (late December 2017) uses the model of the
  month's first session rather than a fit on that day itself.
* np.random is not allowed by the validator, so the initial theta is
  hard-coded: 0.1 times the first 8 draws of
  numpy.random.default_rng(0).standard_normal (what
  default_rng(0).normal(scale=0.1, size=(2, 4)) returns), ordered theta[l, i].
* Basis index convention: qubit i is bit i of the basis index; Z on qubit 0 is
  +1 when bit 0 is 0. The fixed variational part is built as a 16x16 matrix per
  parameter set, so all 17 parameter-shift evaluations run in one batch.
* Standard deviations are population (ddof = 0). RSI = 100 * avg_up /
  (avg_up + avg_down), which is 50 when both are zero. The sigmoid input is
  clipped to [-30, 30] and p to [1e-7, 1 - 1e-7] in the log loss.
* An ETF with fewer than 500 training samples, or incomplete features today,
  gets weight 0.
* lookback = 560: 20 rows of feature warm-up + 500 training sessions + up to
  23 sessions from the month's first session to today, with a margin.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
TRAIN_SIZE = 500
RSI_LEN = 14
SMA_LEN = 20
N_QUBITS = 4
N_LAYERS = 2
N_THETA = N_QUBITS * N_LAYERS
LR = 0.05
BETA1 = 0.9
BETA2 = 0.999
ADAM_EPS = 1e-8
N_ITER = 150
SHIFT = math.pi / 2.0
THETA_INIT = 0.1 * np.array(
    [0.12573022, -0.13210486, 0.64042265, 0.10490012,
     -0.53566937, 0.36159505, 1.30400005, 0.94708096]
)
CNOT_RING = [(0, 1), (1, 2), (2, 3), (3, 0)]

_J = np.arange(2 ** N_QUBITS)
_IDX0 = [_J[((_J >> q) & 1) == 0] for q in range(N_QUBITS)]
_CNOT_PERM = [np.where(((_J >> c) & 1) == 1, _J ^ (1 << t), _J) for c, t in CNOT_RING]
_ZSIGN = np.where((_J & 1) == 0, 1.0, -1.0)
# Parameter sets: base, +shift on each theta_k, -shift on each theta_k.
_SHIFTS = np.vstack([np.zeros(N_THETA), SHIFT * np.eye(N_THETA), -SHIFT * np.eye(N_THETA)])


def _ry(state: np.ndarray, qubit: int, angle: np.ndarray) -> np.ndarray:
    """Apply RY(angle) to ``qubit`` on the last axis of ``state``."""
    i0 = _IDX0[qubit]
    i1 = i0 + (1 << qubit)
    c = np.cos(angle / 2.0)
    s = np.sin(angle / 2.0)
    a0 = state[..., i0]
    a1 = state[..., i1]
    out = np.empty_like(state)
    out[..., i0] = c * a0 - s * a1
    out[..., i1] = s * a0 + c * a1
    return out


def _variational(thetas: np.ndarray) -> np.ndarray:
    """(K, 8) parameters -> (K, 16, 16) matrices R with psi_out = psi_in @ R."""
    k = thetas.shape[0]
    state = np.broadcast_to(np.eye(2 ** N_QUBITS), (k, 16, 16)).copy()
    for layer in range(N_LAYERS):
        for q in range(N_QUBITS):
            state = _ry(state, q, thetas[:, layer * N_QUBITS + q][:, None, None])
        for perm in _CNOT_PERM:
            state = state[..., perm]
    return state


def _encode(x: np.ndarray) -> np.ndarray:
    """(n, 4) angles -> (n, 16) product state RY(x_i)|0> on each qubit."""
    amp = np.ones((x.shape[0], 2 ** N_QUBITS))
    for q in range(N_QUBITS):
        bit = ((_J >> q) & 1) == 1
        amp = amp * np.where(bit, np.sin(x[:, q] / 2.0)[:, None], np.cos(x[:, q] / 2.0)[:, None])
    return amp


def _expect_z0(psi_in: np.ndarray, thetas: np.ndarray) -> np.ndarray:
    """(K, n) expectation of Z on qubit 0."""
    psi = psi_in[None, :, :] @ _variational(thetas)
    return (psi ** 2) @ _ZSIGN


def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


def _fit(psi_in: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Adam on [theta(8), a, b]; returns the fitted parameter vector."""
    params = np.concatenate([THETA_INIT, [1.0, 0.0]])
    m = np.zeros_like(params)
    v = np.zeros_like(params)
    for it in range(1, N_ITER + 1):
        theta, a, b = params[:N_THETA], params[N_THETA], params[N_THETA + 1]
        e_all = _expect_z0(psi_in, theta[None, :] + _SHIFTS)
        e = e_all[0]
        de = (e_all[1:1 + N_THETA] - e_all[1 + N_THETA:]) / 2.0
        resid = _sigmoid(a * e + b) - y
        grad = np.concatenate([
            (de * resid[None, :]).mean(axis=1) * a,
            [float((resid * e).mean()), float(resid.mean())],
        ])
        m = BETA1 * m + (1.0 - BETA1) * grad
        v = BETA2 * v + (1.0 - BETA2) * grad ** 2
        m_hat = m / (1.0 - BETA1 ** it)
        v_hat = v / (1.0 - BETA2 ** it)
        params = params - LR * m_hat / (np.sqrt(v_hat) + ADAM_EPS)
    return params


def _features(p: pd.Series) -> np.ndarray:
    delta = p.diff()
    up = delta.clip(lower=0.0).rolling(RSI_LEN).mean().to_numpy()
    down = (-delta).clip(lower=0.0).rolling(RSI_LEN).mean().to_numpy()
    tot = up + down
    with np.errstate(divide="ignore", invalid="ignore"):
        rsi = np.where(tot > 0, 100.0 * up / tot, 50.0)
    rsi = np.where(np.isfinite(up) & np.isfinite(down), rsi, np.nan)
    f1 = (p / p.shift(1) - 1.0).to_numpy()
    f2 = (p / p.shift(5) - 1.0).to_numpy()
    f4 = (p / p.rolling(SMA_LEN).mean() - 1.0).to_numpy()
    return np.column_stack([f1, f2, (rsi - 50.0) / 50.0, f4])


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "GLD", "TLT"]
    rebalance = "D"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        fit_row = int(np.flatnonzero(months == months[-1])[0])
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = self._weight(prices[t].astype(float), fit_row)
        return out

    def _weight(self, p: pd.Series, fit_row: int) -> float:
        x_all = _features(p)
        px = p.to_numpy()
        n = len(px)
        rows = np.arange(n - 1)
        ok = (
            np.isfinite(x_all[:-1]).all(axis=1)
            & np.isfinite(px[1:]) & np.isfinite(px[:-1])
            & (rows + 1 <= fit_row)
        )
        train = rows[ok][-TRAIN_SIZE:]
        today = x_all[-1]
        if len(train) < TRAIN_SIZE or not np.isfinite(today).all():
            return 0.0
        x_tr = x_all[train]
        y = (px[train + 1] > px[train]).astype(float)
        mean = x_tr.mean(axis=0)
        std = x_tr.std(axis=0)
        std = np.where(std > 0, std, 1.0)
        params = _fit(_encode(2.0 * np.arctan((x_tr - mean) / std)), y)
        psi_today = _encode(2.0 * np.arctan(((today - mean) / std)[None, :]))
        e = _expect_z0(psi_today, params[None, :N_THETA])[0, 0]
        p_up = float(_sigmoid(np.array(params[N_THETA] * e + params[N_THETA + 1])))
        return SLICE if p_up > 0.5 else -SLICE
