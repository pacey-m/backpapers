"""Hedge fund cloning with a Dirichlet particle filter.

Paper: Korsos, L. F. (2026), "The Dirichlet Portfolio Model: Uncovering the
Hidden Composition of Hedge Fund Portfolios", arXiv:2612.37082.
doi:10.48550/arxiv.2612.37082

Rules (meta.json "rules"):
1. Decide on the last session of each month. Take each ticker's adjusted close on
   the last session of every calendar month in the available history, including
   the decision date, and compute simple monthly returns between consecutive
   month-ends.
2. Use the most recent 30 monthly returns (at least 24 are required; otherwise
   hold nothing). The observed series y is QAI's monthly return. The explanatory
   vector r holds the monthly returns of SPY, EFA, EEM, MUB, HYG, MBB, GLD, USO
   and UUP, in that order.
3. Run the particle filter from scratch at every decision with 10,000 particles
   and a random generator re-seeded with 12345.
4. First month of the window: draw each particle's nine weights from a Dirichlet
   distribution with all nine parameters equal to 1.
5. Every later month t: for each particle, take its resampled weights from month
   t-1, multiply each by one plus that asset's return in month t-1, and divide by
   their sum. Draw the new weights from a Dirichlet distribution with parameters
   1600 times this drifted vector.
6. In every month t, give each particle an importance weight proportional to
   (1 + (e / 0.01)^2 / 6) raised to the power -3.5, where e is y in month t minus
   the particle's weights times r in month t (Student-t error with 6 degrees of
   freedom and scale 0.01). Normalise, then resample the 10,000 particles
   multinomially with these probabilities.
7. After the last month (the one just ended), drift every resampled particle by
   that month's asset returns and renormalise it to sum to one. The target
   weights are the average of these drifted particles: the one-step-ahead
   predicted weights.
8. Hold the nine ETFs at the target weights (long only, summing to 100% of NAV)
   until the next month-end. QAI's weight is always 0. No leverage is applied.

Implementation notes
* np.random is not allowed by the validator, so uniforms come from a SplitMix64
  generator in counter form, seeded with 12345. The position in the stream is
  local to each call, so the same prices always give the same weights.
* Gamma draws (normalised into Dirichlet draws) use the Marsaglia-Tsang method,
  with the usual U^(1/a) boost for shapes a below 1. Normals come from the
  Box-Muller transform. Shapes are floored at 1e-8.
* Rows with any missing ticker are dropped before taking month-end closes.
* The decision date's close stands for the current month-end. (This also applies
  to the engine's forced initial decision, which is not a month-end.)
* lookback = 660 sessions covers the 31 month-ends needed for 30 returns.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["SPY", "EFA", "EEM", "MUB", "HYG", "MBB", "GLD", "USO", "UUP"]
TARGET = "QAI"
WINDOW = 30
MIN_RETURNS = 24
PARTICLES = 10_000
SEED = 12345
CONCENTRATION = 1600.0
ERROR_SCALE = 0.01
DOF = 6.0
MIN_SHAPE = 1e-8

# SplitMix64 constants.
GOLDEN = np.uint64(0x9E3779B97F4A7C15)
MIX_1 = np.uint64(0xBF58476D1CE4E5B9)
MIX_2 = np.uint64(0x94D049BB133111EB)


def _uniforms(position: list[int], n: int) -> np.ndarray:
    """Next n uniforms on [0, 1) of the seeded stream; advances position[0]."""
    start = position[0]
    position[0] = start + n
    z = np.arange(start + 1, start + n + 1, dtype=np.uint64) * GOLDEN + np.uint64(SEED)
    z = (z ^ (z >> np.uint64(30))) * MIX_1
    z = (z ^ (z >> np.uint64(27))) * MIX_2
    z = z ^ (z >> np.uint64(31))
    return (z >> np.uint64(11)).astype(np.float64) * 2.0 ** -53


def _normals(position: list[int], n: int) -> np.ndarray:
    """n standard normals (Box-Muller)."""
    half = (n + 1) // 2
    u = _uniforms(position, 2 * half)
    radius = np.sqrt(-2.0 * np.log1p(-u[:half]))
    angle = 2.0 * math.pi * u[half:]
    return np.concatenate([radius * np.cos(angle), radius * np.sin(angle)])[:n]


def _standard_gamma(position: list[int], shape: np.ndarray) -> np.ndarray:
    """One Gamma(shape, 1) draw per element (Marsaglia-Tsang)."""
    a = shape.ravel()
    small = a < 1.0
    d = np.where(small, a + 1.0, a) - 1.0 / 3.0
    c = 1.0 / np.sqrt(9.0 * d)
    draws = np.zeros(a.size)
    pending = np.arange(a.size)
    while pending.size:
        x = _normals(position, pending.size)
        u = _uniforms(position, pending.size)
        v = (1.0 + c[pending] * x) ** 3
        safe_v = np.where(v > 0.0, v, 1.0)
        bound = 0.5 * x ** 2 + d[pending] * (1.0 - safe_v + np.log(safe_v))
        accept = (v > 0.0) & (np.log1p(-u) < bound)
        done = pending[accept]
        draws[done] = d[done] * v[accept]
        pending = pending[~accept]
    boost = _uniforms(position, int(small.sum()))
    draws[small] = draws[small] * (1.0 - boost) ** (1.0 / a[small])
    return draws.reshape(shape.shape)


def _normalise_rows(values: np.ndarray) -> np.ndarray:
    total = values.sum(axis=1, keepdims=True)
    return values / np.where(total > 0.0, total, 1.0)


def _dirichlet(position: list[int], alpha: np.ndarray) -> np.ndarray:
    """One Dirichlet draw per row of alpha."""
    return _normalise_rows(_standard_gamma(position, np.maximum(alpha, MIN_SHAPE)))


def _predicted_weights(y: np.ndarray, r: np.ndarray) -> np.ndarray:
    """Filter the months of y and r, then predict next month's weights."""
    position = [0]
    drifted = np.ones((PARTICLES, r.shape[1]))
    for month in range(len(y)):
        alpha = drifted if month == 0 else CONCENTRATION * drifted
        particles = _dirichlet(position, alpha)

        error = y[month] - particles @ r[month]
        log_weight = -0.5 * (DOF + 1.0) * np.log1p((error / ERROR_SCALE) ** 2 / DOF)
        probability = np.exp(log_weight - log_weight.max())
        cumulative = np.cumsum(probability / probability.sum())

        chosen = np.searchsorted(cumulative, _uniforms(position, PARTICLES), side="right")
        resampled = particles[np.minimum(chosen, PARTICLES - 1)]
        # Drift by this month's returns: the prior for the next month.
        drifted = _normalise_rows(resampled * (1.0 + r[month]))

    mean = drifted.mean(axis=0)
    return mean / mean.sum()


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "MUB", "HYG", "MBB", "GLD", "USO", "UUP", "QAI"]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        complete = prices[ASSETS + [TARGET]].dropna()
        month_end = complete.groupby(complete.index.to_period("M")).last()
        returns = (month_end / month_end.shift(1) - 1.0).iloc[1:].iloc[-WINDOW:]

        result = {ticker: 0.0 for ticker in self.universe}
        if len(returns) < MIN_RETURNS:
            return result

        target = _predicted_weights(
            returns[TARGET].to_numpy(dtype=float),
            returns[ASSETS].to_numpy(dtype=float),
        )
        for ticker, weight in zip(ASSETS, target):
            result[ticker] = float(weight)
        return result
