"""Rachev-ratio allocation across 12 multi-asset ETFs.

Paper: He, Y. (2026), "Rachev-Ratio Portfolio Optimization with TimeGAN
Scenarios: Replacement versus Supplementation". arXiv:2610.24544
(Only the historical-scenario portfolio is tested.)

Rules (meta.json "rules"):
1. Traded assets are DBC, EEM, EFA, GLD, HYG, IEF, IWM, LQD, QQQ, SPY, TLT and
   USO. ^IRX is a signal only and always has weight 0.
2. Decide at the last session of each month, using data up to and including
   that session.
3. Take the last 660 daily simple returns of the 12 ETFs (661 adjusted closes),
   keeping only sessions on which all 12 have a price. If fewer than 660
   returns are available, hold no position.
4. Daily risk-free rate: rf = (1 + y/100)^(1/252) - 1, where y is the latest
   ^IRX close available on the decision date (in percent; negative values are
   set to 0). The same rf is subtracted from every one of the 660 scenarios.
5. For a weight vector w (each weight between 0 and 1, weights summing to 1),
   the scenario excess returns are x_j = sum_i w_i r_ij - rf, each with
   probability 1/660.
6. U is the mean of the 33 largest x_j (the top 5%) and L is the mean of the 33
   smallest (the bottom 5%). The objective is RR(w) = U / max(|L|, 1e-8).
   Choose w to maximise RR.
7. Search from 21 starting points: equal weights, the 12 single-asset
   portfolios, and 8 random portfolios drawn from a flat Dirichlet distribution
   (all parameters 1) with numpy's default_rng(12345), recreated at every
   decision so the same 8 points are used each month.
8. From each start run 300 steps of projected subgradient ascent. Let a_U be
   the mean asset-return vector over the 33 scenarios forming U, a_L the same
   over the 33 forming L, D = max(|L|, 1e-8), and s = sign(L) if |L| > 1e-8,
   otherwise 0. The subgradient is g = a_U / D - U * s * a_L / D^2.
9. Step k (k = 0 to 299): move w to the Euclidean projection onto the simplex
   of w + (0.1 / sqrt(k + 1)) * g / ||g||. If ||g|| is zero, stop that start.
10. Evaluate RR at every starting point and every iterate, and take the single
    weight vector with the highest value across all starts (the first one found
    in case of an exact tie) as the target.
11. Hold the target weights, fully invested, long only and without leverage,
    until the next month-end decision, letting them drift in between.

Implementation notes
* Random starts: the validator forbids numpy's random module, so the stream of
  default_rng(12345) is reproduced here with integer arithmetic: SeedSequence
  hashing, the PCG64 generator, and the ziggurat exponential sampler (a
  Dirichlet draw with all parameters 1 is 12 standard exponentials divided by
  their sum). The ziggurat tables are rebuilt from their defining recurrence,
  so the points may differ from numpy's in the last few digits. For reference,
  numpy's first uniform draw for this seed is 0.22733602246716966.
* The generator state lives in one-element lists local to each call, so nothing
  is kept between calls.
* The 21 starts run as one batch. The best point is tracked per start (replaced
  only by a strictly higher RR) and then the first best start is taken, which
  gives the same "first found" result as running the starts one after another.
* Tails are picked with a stable sort. a_U and a_L use raw asset returns.
* Target weights below 1e-6 are set to 0 and the rest renormalised.
* If ^IRX has no value anywhere in the window, no position is held.
* lookback = 680 leaves a few spare rows in case some sessions are dropped.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["DBC", "EEM", "EFA", "GLD", "HYG", "IEF", "IWM", "LQD", "QQQ", "SPY", "TLT", "USO"]
RATE = "^IRX"

N_RETURNS = 660
N_TAIL = 33
FLOOR = 1e-8
N_STEPS = 300
STEP_SIZE = 0.1
N_RANDOM = 8
SEED = 12345
MIN_WEIGHT = 1e-6

# SeedSequence and PCG64 constants
MASK32 = (1 << 32) - 1
MASK64 = (1 << 64) - 1
MASK128 = (1 << 128) - 1
INIT_A = 0x43B0D7E5
MULT_A = 0x931E8875
INIT_B = 0x8B51F9DD
MULT_B = 0x58F38DED
MIX_MULT_L = 0xCA01F9DD
MIX_MULT_R = 0x4973F715
PCG_MULT = (2549297995355413924 << 64) | 4865540595714422341

# Ziggurat constants for the standard exponential
ZIG_R = 7.69711747013104972
ZIG_V = 3.949659822581572e-3


def _seed_words(seed: int) -> list[int]:
    """The four 64-bit words SeedSequence(seed) hands to PCG64 (seed < 2**32)."""
    hash_const = [INIT_A]

    def hashmix(value: int) -> int:
        value ^= hash_const[0]
        hash_const[0] = (hash_const[0] * MULT_A) & MASK32
        value = (value * hash_const[0]) & MASK32
        return value ^ (value >> 16)

    pool = [hashmix(seed if i == 0 else 0) for i in range(4)]
    for src in range(4):
        for dst in range(4):
            if src != dst:
                mixed = (MIX_MULT_L * pool[dst] - MIX_MULT_R * hashmix(pool[src])) & MASK32
                pool[dst] = mixed ^ (mixed >> 16)

    const = INIT_B
    words = []
    for i in range(8):
        value = pool[i % 4] ^ const
        const = (const * MULT_B) & MASK32
        value = (value * const) & MASK32
        words.append(value ^ (value >> 16))
    return [words[2 * i] | (words[2 * i + 1] << 32) for i in range(4)]


def _ziggurat_tables() -> tuple[list[int], list[float], list[float]]:
    """The 256-layer tables (ke, we, fe) for 53-bit exponential sampling."""
    scale = 2.0 ** 53
    q = ZIG_V / math.exp(-ZIG_R)
    ke = [0] * 256
    we = [0.0] * 256
    fe = [0.0] * 256
    ke[0] = int(ZIG_R / q * scale)
    we[0] = q / scale
    we[255] = ZIG_R / scale
    fe[0] = 1.0
    fe[255] = math.exp(-ZIG_R)
    x = ZIG_R
    for i in range(254, 0, -1):
        inner = -math.log(ZIG_V / x + math.exp(-x))
        ke[i + 1] = int(inner / x * scale)
        we[i] = inner / scale
        fe[i] = math.exp(-inner)
        x = inner
    return ke, we, fe


def _random_starts() -> np.ndarray:
    """8 flat-Dirichlet portfolios from the seed-12345 stream, shape (12, 8)."""
    words = _seed_words(SEED)
    init_state = (words[0] << 64) | words[1]
    inc = ((((words[2] << 64) | words[3]) << 1) | 1) & MASK128
    state = [(((inc + init_state) & MASK128) * PCG_MULT + inc) & MASK128]
    ke, we, fe = _ziggurat_tables()

    def next_uint64() -> int:
        state[0] = (state[0] * PCG_MULT + inc) & MASK128
        rot = state[0] >> 122
        value = ((state[0] >> 64) ^ state[0]) & MASK64
        return ((value >> rot) | (value << (64 - rot))) & MASK64

    def next_double() -> float:
        return (next_uint64() >> 11) * (1.0 / 9007199254740992.0)

    def exponential() -> float:
        while True:
            bits = next_uint64() >> 3
            layer = bits & 0xFF
            bits >>= 8
            x = bits * we[layer]
            if bits < ke[layer]:
                return x
            if layer == 0:
                return ZIG_R - math.log1p(-next_double())
            if (fe[layer - 1] - fe[layer]) * next_double() + fe[layer] < math.exp(-x):
                return x

    points = []
    for _ in range(N_RANDOM):
        draws = [exponential() for _ in ASSETS]
        total = 0.0
        for draw in draws:
            total += draw
        points.append([draw * (1.0 / total) for draw in draws])
    return np.array(points).T


def _project_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection of each column of v onto the probability simplex."""
    n, m = v.shape
    u = -np.sort(-v, axis=0)
    excess = np.cumsum(u, axis=0) - 1.0
    count = np.arange(1, n + 1)[:, None]
    positive = u - excess / count > 0.0
    rho = n - 1 - np.argmax(positive[::-1], axis=0)
    theta = excess[rho, np.arange(m)] / (rho + 1)
    return np.maximum(v - theta, 0.0)


def _max_rachev(returns: np.ndarray, rf: float) -> np.ndarray:
    """Multi-start projected subgradient ascent on the Rachev ratio."""
    n_assets = returns.shape[1]
    w = np.column_stack(
        [np.full(n_assets, 1.0 / n_assets), np.eye(n_assets), _random_starts()]
    )
    n_starts = w.shape[1]
    active = np.ones(n_starts, dtype=bool)
    best_rr = np.full(n_starts, -np.inf)
    best_w = w.copy()

    for k in range(N_STEPS + 1):
        x = returns @ w - rf
        order = np.argsort(x, axis=0, kind="stable")
        low = order[:N_TAIL]
        high = order[-N_TAIL:]
        lower = np.take_along_axis(x, low, axis=0).mean(axis=0)
        upper = np.take_along_axis(x, high, axis=0).mean(axis=0)
        denom = np.maximum(np.abs(lower), FLOOR)
        rr = upper / denom

        better = rr > best_rr
        best_rr = np.where(better, rr, best_rr)
        best_w = np.where(better, w, best_w)
        if k == N_STEPS:
            break

        a_upper = returns[high].mean(axis=0).T
        a_lower = returns[low].mean(axis=0).T
        sign = np.where(np.abs(lower) > FLOOR, np.sign(lower), 0.0)
        grad = a_upper / denom - upper * sign * a_lower / denom ** 2
        norm = np.sqrt((grad ** 2).sum(axis=0))
        active = active & (norm > 0.0)
        if not active.any():
            break
        step = STEP_SIZE / math.sqrt(k + 1)
        moved = _project_simplex(w + step * grad / np.where(norm > 0.0, norm, 1.0))
        w = np.where(active, moved, w)

    return best_w[:, int(np.argmax(best_rr))]


class Strategy(BaseStrategy):
    universe = ["DBC", "EEM", "EFA", "GLD", "HYG", "IEF", "IWM", "LQD", "QQQ", "SPY", "TLT", "USO", "^IRX"]
    rebalance = "M"
    lookback = 680

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[ASSETS].dropna().to_numpy(dtype=float)[-(N_RETURNS + 1):]
        rates = prices[RATE].dropna()
        if len(closes) < N_RETURNS + 1 or rates.empty:
            return {}
        returns = closes[1:] / closes[:-1] - 1.0
        annual_yield = max(float(rates.iloc[-1]), 0.0)
        rf = (1.0 + annual_yield / 100.0) ** (1.0 / 252.0) - 1.0

        target = _max_rachev(returns, rf)
        target = np.where(target < MIN_WEIGHT, 0.0, target)
        target = target / target.sum()

        result = {ticker: float(weight) for ticker, weight in zip(ASSETS, target)}
        result[RATE] = 0.0
        return result
