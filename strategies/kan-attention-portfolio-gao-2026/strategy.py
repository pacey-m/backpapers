"""Sharpe-trained attention and KAN allocation across twelve ETFs.

Paper: Gao, H. and Sharma, S. (2026), "Decision-oriented Portfolio Choice: The
Economic Role of Functional Architecture", SSRN. doi:10.2139/ssrn.7816878

Rules (meta.json "rules"):
1. Universe: the 12 ETFs, in the order listed. On the last session of each
   month, the model is retrained from scratch and then used to set weights. It
   uses only closes up to and including that day.
2. Daily simple returns are computed from adjusted closes. For each ETF, sigma
   is the standard deviation of its daily returns over the last 564 returns
   available on the decision date.
3. Inputs for ETF i on day t: (a) the 20 most recent daily returns x_k
   (k = 1..20, ending at day t), each divided by sigma and clipped to [-5, 5];
   (b) u2 = the sum of the last 60 daily returns divided by (sigma * sqrt(60));
   (c) u3 = the standard deviation of the last 20 daily returns divided by
   sigma, minus 1.
4. Attention aggregation, shared by all ETFs: score_k = a * x_k + b_k,
   alpha = softmax of the 20 scores, and u1 = sqrt(20) * sum of alpha_k * x_k.
   Here a and b_1..b_20 are trainable.
5. u1, u2 and u3 are each clipped to [-3, 3].
6. KAN layer, shared by all ETFs: the ETF score is s = sum over j = 1..3 of
   [ w_j * u_j + sum over m = 1..5 of c_jm * exp(-(u_j - g_m)^2) ], with fixed
   centres g = -2, -1, 0, 1, 2. Here w_j and c_jm are trainable. There are 39
   trainable parameters in total.
7. Portfolio weights are the softmax of the 12 ETF scores: all weights are
   positive and sum to 1.
8. Training samples are the 504 most recent days t whose next-day return is
   known on the decision date. Each sample's portfolio return is the sum of the
   weights computed from day t inputs times the ETF returns on day t+1.
9. Objective: maximise mean / standard deviation of the 504 portfolio returns,
   minus 0.001 times the sum of squares of all parameters. Trading costs are not
   part of the objective.
10. Optimiser: full-batch Adam gradient ascent with all parameters starting at
    zero, learning rate 0.01, beta1 = 0.9, beta2 = 0.999, epsilon = 1e-8, and
    exactly 200 iterations.
11. After training, compute the inputs on the decision date and hold the
    resulting softmax weights until the next month-end. The portfolio is always
    fully invested, long only, with no leverage.
12. If fewer than 565 daily returns are available for any ETF, hold equal
    weights of 1/12.

Implementation notes
* All standard deviations (sigma, the 20-day one in u3 and the one in the
  objective) are population standard deviations (ddof = 0).
* 1e-12 is added to the portfolio standard deviation to avoid division by zero.
  A zero sigma is replaced by 1.
* The 564 returns ending on the decision date give 505 feature days: 504
  training samples plus the decision date itself. The same sigma is used for
  both. Rule 12 asks for 565 returns, so lookback is 566 closes.
* The gradient is computed by hand. It is zero through u1 where u1 is clipped.
* The engine's forced initial decision is not a month-end; the model is trained
  and applied on that date in the same way.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = [
    "SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ",
    "TLT", "IEF", "LQD", "HYG", "GLD", "DBC",
]

MIN_RETURNS = 565
SIGMA_WINDOW = 564
TRAIN_SAMPLES = 504
LAGS = 20
MOMENTUM_WINDOW = 60
RETURN_CLIP = 5.0
FEATURE_CLIP = 3.0
CENTRES = (-2.0, -1.0, 0.0, 1.0, 2.0)
N_PARAMS = 1 + LAGS + 3 + 3 * len(CENTRES)

L2_PENALTY = 0.001
LEARNING_RATE = 0.01
BETA1 = 0.9
BETA2 = 0.999
EPSILON = 1e-8
ITERATIONS = 200
STD_FLOOR = 1e-12


def _softmax(values: np.ndarray) -> np.ndarray:
    """Softmax over the last axis."""
    exp = np.exp(values - values.max(axis=-1, keepdims=True))
    return exp / exp.sum(axis=-1, keepdims=True)


def _inputs(returns: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Inputs for every day with a full 60-day history.

    ``returns`` is (days, assets). Gives x (samples, assets, lags) and the
    clipped u2 and u3 (samples, assets). The last sample is the last day.
    """
    sigma = returns.std(axis=0)
    sigma = np.where(sigma > 0.0, sigma, 1.0)
    days = np.arange(MOMENTUM_WINDOW - 1, len(returns))
    recent = returns[days[:, None] + np.arange(1 - LAGS, 1)]
    longer = returns[days[:, None] + np.arange(1 - MOMENTUM_WINDOW, 1)]
    x = np.clip(recent / sigma, -RETURN_CLIP, RETURN_CLIP).transpose(0, 2, 1)
    u2 = longer.sum(axis=1) / (sigma * np.sqrt(MOMENTUM_WINDOW))
    u3 = recent.std(axis=1) / sigma - 1.0
    return (
        x,
        np.clip(u2, -FEATURE_CLIP, FEATURE_CLIP),
        np.clip(u3, -FEATURE_CLIP, FEATURE_CLIP),
    )


def _forward(
    theta: np.ndarray, x: np.ndarray, u2: np.ndarray, u3: np.ndarray
) -> tuple[np.ndarray, ...]:
    """ETF scores, plus the intermediate values the gradient needs."""
    a = theta[0]
    b = theta[1:1 + LAGS]
    w = theta[1 + LAGS:4 + LAGS]
    c = theta[4 + LAGS:].reshape(3, len(CENTRES))

    alpha = _softmax(a * x + b)
    pooled = (alpha * x).sum(axis=-1)
    u1_raw = np.sqrt(LAGS) * pooled
    u1 = np.clip(u1_raw, -FEATURE_CLIP, FEATURE_CLIP)

    u = np.stack([u1, u2, u3], axis=-1)
    distance = u[..., None] - np.array(CENTRES)
    basis = np.exp(-(distance ** 2))
    scores = (u * w).sum(axis=-1) + (basis * c).sum(axis=(-2, -1))
    return scores, alpha, pooled, u1_raw, u, distance, basis


def _gradient(
    theta: np.ndarray,
    x: np.ndarray,
    u2: np.ndarray,
    u3: np.ndarray,
    next_returns: np.ndarray,
) -> np.ndarray:
    """Gradient of (Sharpe ratio - L2 penalty) with respect to the parameters."""
    scores, alpha, pooled, u1_raw, u, distance, basis = _forward(theta, x, u2, u3)
    weights = _softmax(scores)
    portfolio = (weights * next_returns).sum(axis=1)
    n = len(portfolio)
    mean = portfolio.mean()
    std = portfolio.std() + STD_FLOOR

    d_portfolio = 1.0 / (n * std) - mean * (portfolio - mean) / (n * std ** 3)
    d_scores = d_portfolio[:, None] * weights * (next_returns - portfolio[:, None])

    w = theta[1 + LAGS:4 + LAGS]
    c = theta[4 + LAGS:].reshape(3, len(CENTRES))
    grad_w = (d_scores[..., None] * u).sum(axis=(0, 1))
    grad_c = (d_scores[..., None, None] * basis).sum(axis=(0, 1))

    d_basis_u1 = -2.0 * distance[..., 0, :] * basis[..., 0, :]
    d_score_u1 = w[0] + (d_basis_u1 * c[0]).sum(axis=-1)
    d_u1 = d_scores * d_score_u1 * (np.abs(u1_raw) <= FEATURE_CLIP)
    d_attention = (np.sqrt(LAGS) * d_u1)[..., None] * alpha * (x - pooled[..., None])
    grad_a = (d_attention * x).sum()
    grad_b = d_attention.sum(axis=(0, 1))

    grad = np.concatenate([[grad_a], grad_b, grad_w, grad_c.ravel()])
    return grad - 2.0 * L2_PENALTY * theta


def _train(
    x: np.ndarray, u2: np.ndarray, u3: np.ndarray, next_returns: np.ndarray
) -> np.ndarray:
    """Full-batch Adam gradient ascent from all-zero parameters."""
    theta = np.zeros(N_PARAMS)
    first = np.zeros(N_PARAMS)
    second = np.zeros(N_PARAMS)
    for step in range(1, ITERATIONS + 1):
        grad = _gradient(theta, x, u2, u3, next_returns)
        first = BETA1 * first + (1.0 - BETA1) * grad
        second = BETA2 * second + (1.0 - BETA2) * grad ** 2
        first_hat = first / (1.0 - BETA1 ** step)
        second_hat = second / (1.0 - BETA2 ** step)
        theta = theta + LEARNING_RATE * first_hat / (np.sqrt(second_hat) + EPSILON)
    return theta


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "M"
    lookback = MIN_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKERS].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        if len(returns) < MIN_RETURNS or not np.isfinite(returns[-MIN_RETURNS:]).all():
            return {t: 1.0 / len(TICKERS) for t in TICKERS}

        returns = returns[-SIGMA_WINDOW:]
        x, u2, u3 = _inputs(returns)
        # Samples before the decision date have a known next-day return.
        theta = _train(
            x[-TRAIN_SAMPLES - 1:-1],
            u2[-TRAIN_SAMPLES - 1:-1],
            u3[-TRAIN_SAMPLES - 1:-1],
            returns[-TRAIN_SAMPLES:],
        )
        scores = _forward(theta, x[-1:], u2[-1:], u3[-1:])[0]
        allocation = _softmax(scores)[0]
        return {t: float(allocation[i]) for i, t in enumerate(TICKERS)}
