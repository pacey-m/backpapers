"""Sharpe-trained Attention-KAN on G10 currencies.

Paper: Gao, H. and Sharma, S. (2026), "Decision-oriented Portfolio Choice: The
Economic Role of Functional Architecture", SSRN. doi:10.2139/ssrn.7816878

Rules (meta.json "rules"):
1. Universe: nine non-dollar currencies: EUR, GBP, AUD, NZD (pairs EUR_USD,
   GBP_USD, AUD_USD, NZD_USD) and JPY, CHF, CAD, NOK, SEK (pairs USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK). Rebalance on the last session of each
   month.
2. Currency prices: express every currency in US dollars. Use the pair price for
   XXX_USD pairs and 1 divided by the pair price for USD_XXX pairs. Daily returns
   are simple returns of these dollar prices (spot only, without interest).
3. Features for currency i at date s: take the last 60 daily returns up to and
   including s and split them into 12 consecutive non-overlapping blocks of 5
   sessions, ordered oldest to newest. Token x_k (k = 1..12) is the sum of the
   returns in block k divided by (the standard deviation of those 60 daily
   returns times sqrt(5)), clipped to [-5, 5].
4. Attention pooling (parameters shared by all currencies): token embedding
   h_k = x_k * u + q_k, where u and each position vector q_k have 4 elements. The
   score is e_k = (v . h_k) / 2, the attention weights are a = softmax(e) over
   the 12 tokens, and z = sum over k of a_k * h_k (4 elements).
5. KAN allocator (shared by all currencies): a two-layer network of shape
   4 -> 4 -> 1. Each layer applies tanh to its inputs, giving t_j, and outputs
   y_o = sum over j of [w_oj * silu(t_j) + sum over m of
   c_ojm * exp(-((t_j - g_m) / 0.5)^2)], with silu(t) = t / (1 + exp(-t)) and
   5 centres g_m = -1, -0.5, 0, 0.5, 1. The single output of the second layer is
   the currency's score.
6. Portfolio weights at date s: softmax of the nine scores minus 1/9. The nine
   currency weights therefore sum to zero (dollar-neutral), and their gross
   exposure is below 2. No further scaling.
7. Training data at each month-end T: all sample dates s that have 60 prior
   returns and whose 21-session forward return ends on or before T, keeping the
   most recent 500 such dates (consecutive, overlapping). The target for currency
   i is its dollar price at s+21 divided by its price at s, minus 1. If fewer
   than 250 samples exist, hold no positions.
8. Objective: the portfolio return of sample s is the sum over currencies of
   weight times forward return. Maximise mean / standard deviation of these
   sample returns (population standard deviation plus 1e-8), minus an L2 penalty
   of 0.0001 times the sum of squared parameters.
9. Retrain from scratch every month with full-batch Adam (learning rate 0.01,
   beta1 0.9, beta2 0.999, epsilon 1e-8) for 200 steps. All parameters (u, v, q,
   w, c) start as independent normal draws with standard deviation 0.1.
10. Train three models with random seeds 0, 1 and 2, compute each model's
    weights from the features at date T, and average the three weight vectors.
11. Trading: the pair weight equals the currency weight for XXX_USD pairs and
    minus the currency weight for USD_XXX pairs. Hold until the next month-end.
    Expected to be invested long-short at all times.

Implementation notes
* The engine does not allow numpy's random module, so the normal draws come from
  a seeded SplitMix64 generator with the Box-Muller transform. They are drawn in
  the order u, v, q, w1, c1, w2, c2. The values differ from NumPy's for the same
  seed.
* The standard deviation in rule 3 is the population one. If it is zero, that
  currency's tokens are 0.
* Missing prices are forward-filled; leading rows with any missing price are
  dropped.
* Adam uses the usual bias correction. Backpropagation is written by hand.
* lookback = 581 rows: 60 returns before the first of 500 samples, and 21
  sessions after the last one.
* The engine's one forced initial decision is treated like a month-end, with the
  decision date as T.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
N_CCY = len(PAIRS)

N_TOKENS = 12
BLOCK = 5
FEATURE_RETURNS = N_TOKENS * BLOCK
CLIP = 5.0
HORIZON = 21
MAX_SAMPLES = 500
MIN_SAMPLES = 250

EMBED = 4
CENTRES = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
WIDTH = 0.5
# Parameter shapes in draw order: u, v, q, w1, c1, w2, c2.
SHAPES = [
    (EMBED,),
    (EMBED,),
    (N_TOKENS, EMBED),
    (EMBED, EMBED),
    (EMBED, EMBED, len(CENTRES)),
    (1, EMBED),
    (1, EMBED, len(CENTRES)),
]
N_PARAMS = sum(math.prod(shape) for shape in SHAPES)

SEEDS = (0, 1, 2)
INIT_SD = 0.1
STEPS = 200
LEARNING_RATE = 0.01
BETA1 = 0.9
BETA2 = 0.999
ADAM_EPS = 1e-8
L2 = 1e-4
SHARPE_EPS = 1e-8

MASK64 = (1 << 64) - 1


def _uniforms(seed: int, count: int) -> list[float]:
    """Deterministic uniforms in (0, 1] from the SplitMix64 generator."""
    state = seed
    out = []
    for _ in range(count):
        state = (state + 0x9E3779B97F4A7C15) & MASK64
        mixed = state
        mixed = ((mixed ^ (mixed >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        mixed = ((mixed ^ (mixed >> 27)) * 0x94D049BB133111EB) & MASK64
        mixed = mixed ^ (mixed >> 31)
        out.append(((mixed >> 11) + 0.5) / float(1 << 53))
    return out


def _initial_parameters(seed: int) -> np.ndarray:
    """N(0, INIT_SD^2) draws for all parameters (Box-Muller)."""
    uniforms = _uniforms(seed, N_PARAMS + N_PARAMS % 2)
    draws = []
    for u1, u2 in zip(uniforms[0::2], uniforms[1::2]):
        radius = math.sqrt(-2.0 * math.log(u1))
        draws.append(radius * math.cos(2.0 * math.pi * u2))
        draws.append(radius * math.sin(2.0 * math.pi * u2))
    return INIT_SD * np.array(draws[:N_PARAMS])


def _unpack(theta: np.ndarray) -> list[np.ndarray]:
    parts = []
    start = 0
    for shape in SHAPES:
        size = math.prod(shape)
        parts.append(theta[start:start + size].reshape(shape))
        start += size
    return parts


def _softmax(values: np.ndarray) -> np.ndarray:
    """Softmax over the last axis."""
    expo = np.exp(values - values.max(axis=-1, keepdims=True))
    return expo / expo.sum(axis=-1, keepdims=True)


def _kan_forward(inputs: np.ndarray, w: np.ndarray, c: np.ndarray) -> tuple[np.ndarray, tuple]:
    t = np.tanh(inputs)
    sig = 1.0 / (1.0 + np.exp(-t))
    silu = t * sig
    diff = t[:, :, None] - CENTRES
    basis = np.exp(-((diff / WIDTH) ** 2))
    out = silu @ w.T + basis.reshape(len(t), -1) @ c.reshape(len(c), -1).T
    return out, (t, sig, silu, diff, basis)


def _kan_backward(
    d_out: np.ndarray, w: np.ndarray, c: np.ndarray, cache: tuple
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Gradients with respect to w, c and the layer inputs."""
    t, sig, silu, diff, basis = cache
    n, n_in, n_basis = basis.shape
    d_w = d_out.T @ silu
    d_c = (d_out.T @ basis.reshape(n, n_in * n_basis)).reshape(c.shape)
    d_silu = sig + t * sig * (1.0 - sig)
    d_basis = basis * (-2.0 * diff / WIDTH ** 2)
    through_c = (d_out @ c.reshape(len(c), -1)).reshape(n, n_in, n_basis)
    d_t = (d_out @ w) * d_silu + (through_c * d_basis).sum(axis=2)
    return d_w, d_c, d_t * (1.0 - t ** 2)


def _forward(theta: np.ndarray, x: np.ndarray) -> tuple[np.ndarray, tuple]:
    """Scores for tokens x of shape (n, N_TOKENS)."""
    u, v, q, w1, c1, w2, c2 = _unpack(theta)
    attn = _softmax((x * (v @ u) + q @ v) / 2.0)
    attn_x = (attn * x).sum(axis=1)
    z = attn_x[:, None] * u + attn @ q
    hidden, cache1 = _kan_forward(z, w1, c1)
    scores, cache2 = _kan_forward(hidden, w2, c2)
    return scores[:, 0], (attn, attn_x, cache1, cache2)


def _gradient(theta: np.ndarray, x: np.ndarray, forward_returns: np.ndarray) -> np.ndarray:
    """Gradient of the loss -Sharpe + L2 * sum(theta^2)."""
    u, v, q, w1, c1, w2, c2 = _unpack(theta)
    scores, (attn, attn_x, cache1, cache2) = _forward(theta, x)

    probs = _softmax(scores.reshape(-1, N_CCY))
    portfolio = ((probs - 1.0 / N_CCY) * forward_returns).sum(axis=1)
    n_samples = len(portfolio)
    mean = portfolio.mean()
    sd = portfolio.std()
    denom = sd + SHARPE_EPS
    d_sharpe = 1.0 / (n_samples * denom) - mean * (portfolio - mean) / (
        n_samples * max(sd, 1e-12) * denom ** 2
    )
    d_weights = -d_sharpe[:, None] * forward_returns
    d_scores = probs * (d_weights - (probs * d_weights).sum(axis=1, keepdims=True))

    d_w2, d_c2, d_hidden = _kan_backward(d_scores.reshape(-1, 1), w2, c2, cache2)
    d_w1, d_c1, d_z = _kan_backward(d_hidden, w1, c1, cache1)

    # Attention pooling.
    h_dot_dz = x * (d_z @ u)[:, None] + d_z @ q.T
    d_e = attn * (h_dot_dz - (attn * h_dot_dz).sum(axis=1, keepdims=True))
    d_e_x = (d_e * x).sum()
    d_e_by_token = d_e.sum(axis=0)
    d_u = attn_x @ d_z + d_e_x * v / 2.0
    d_v = (d_e_x * u + d_e_by_token @ q) / 2.0
    d_q = attn.T @ d_z + d_e_by_token[:, None] * v / 2.0

    grads = [d_u, d_v, d_q, d_w1, d_c1, d_w2, d_c2]
    return np.concatenate([g.ravel() for g in grads]) + 2.0 * L2 * theta


def _train(seed: int, x: np.ndarray, forward_returns: np.ndarray) -> np.ndarray:
    """Full-batch Adam from a fresh start."""
    theta = _initial_parameters(seed)
    first = np.zeros_like(theta)
    second = np.zeros_like(theta)
    for step in range(1, STEPS + 1):
        grad = _gradient(theta, x, forward_returns)
        first = BETA1 * first + (1.0 - BETA1) * grad
        second = BETA2 * second + (1.0 - BETA2) * grad ** 2
        first_hat = first / (1.0 - BETA1 ** step)
        second_hat = second / (1.0 - BETA2 ** step)
        theta = theta - LEARNING_RATE * first_hat / (np.sqrt(second_hat) + ADAM_EPS)
    return theta


def _tokens(returns: np.ndarray, dates: np.ndarray) -> np.ndarray:
    """Tokens of shape (len(dates), N_CCY, N_TOKENS).

    ``returns[s - 1]`` is the return ending on price row s.
    """
    windows = returns[dates[:, None] + np.arange(-FEATURE_RETURNS, 0)]
    sd = windows.std(axis=1)
    blocks = windows.reshape(len(dates), N_TOKENS, BLOCK, N_CCY).sum(axis=2)
    scale = np.where(sd > 0.0, sd * math.sqrt(BLOCK), 1.0)
    tokens = np.where(sd[:, None, :] > 0.0, blocks / scale[:, None, :], 0.0)
    return np.clip(tokens, -CLIP, CLIP).transpose(0, 2, 1)


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = FEATURE_RETURNS + MAX_SAMPLES + HORIZON

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in PAIRS}
        clean = prices.reindex(columns=PAIRS).ffill().dropna()
        n_rows = len(clean)

        samples = np.arange(FEATURE_RETURNS, n_rows - HORIZON)[-MAX_SAMPLES:]
        if len(samples) < MIN_SAMPLES:
            return flat

        # +1 where the pair is XXX_USD, -1 where it is USD_XXX.
        sign = np.array([-1.0 if pair.startswith("USD_") else 1.0 for pair in PAIRS])
        quoted = clean.to_numpy(dtype=float)
        dollar = np.where(sign > 0.0, quoted, 1.0 / quoted)
        returns = dollar[1:] / dollar[:-1] - 1.0

        train_x = _tokens(returns, samples).reshape(-1, N_TOKENS)
        current_x = _tokens(returns, np.array([n_rows - 1])).reshape(-1, N_TOKENS)
        targets = dollar[samples + HORIZON] / dollar[samples] - 1.0

        total = np.zeros(N_CCY)
        for seed in SEEDS:
            theta = _train(seed, train_x, targets)
            scores, _ = _forward(theta, current_x)
            total = total + _softmax(scores) - 1.0 / N_CCY
        pair_weights = sign * total / len(SEEDS)

        if not np.isfinite(pair_weights).all():
            return flat
        return {pair: float(weight) for pair, weight in zip(PAIRS, pair_weights)}
