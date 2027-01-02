"""Volatility regime clustering: switch between SPY and gold.

Paper: Prakash, A., James, N., Menzies, M. and Francis, G. (2022), "Structural
clustering of volatility regimes for dynamic trading strategies", Applied
Mathematical Finance 28, 236-274. doi:10.1080/1350486x.2021.2007146
(arXiv:2004.09963)

Rules (meta.json "rules"):
1. Each day the whole portfolio is in one ETF: SPY (100%) when the current regime
   is judged calm, or GLD (100%) when it is judged volatile. There are no short
   positions and no leverage. The paper does not report how often the rule is out
   of SPY.
2. Time is cut into fixed four-calendar-year trading blocks starting in 2008,
   2012, 2016, 2020, 2024 and so on. The model for a block is fitted only on the
   four calendar years just before it (2016-2019 for the 2020-2023 block,
   2020-2023 for the 2024-2027 block) and stays fixed for the whole block. The
   first block that can be traded with our data is 2020-2023.
3. Take SPY daily log returns of the training window. Split them into segments at
   changes in variance with a sequential Mood-test change-point procedure.
   Returns are fed in one at a time. With N returns since the current segment
   start, and for each split with m returns before it (m at least 30) and
   n = N - m after it (n at least 2), rank all N returns and compute M = sum over
   the first m of (rank - (N+1)/2)^2. Standardise it as
   |M - m(N^2-1)/12| / sqrt(m n (N+1)(N^2-4)/180).
4. A change point is declared when the largest standardised statistic over all
   splits exceeds the threshold h = 4.0 (our choice, approximating the CPM
   package's thresholds for an average run length of 10,000). The segment ends at
   the maximising split, and the procedure restarts from the first return after
   it, so every completed segment has at least 30 returns. The returns after the
   last change point form the final segment.
5. Compute the 1-Wasserstein distance between the empirical return distributions
   of every pair of the m segments, as the integral of the absolute difference of
   their empirical distribution functions. This gives an m-by-m distance matrix D.
6. Build the self-tuning affinity A[i,j] = exp(-D[i,j]^2 / (s_i s_j)), where s_i
   is the distance from segment i to its K-th nearest other segment and
   K = ceil(sqrt(m)), capped at m-1 (cap is our choice). Set the diagonal of A to
   zero (our choice). Form L_sym = Deg^(-1/2) (Deg - A) Deg^(-1/2), where Deg
   holds the row sums of A.
7. Choose the number of clusters r by the eigengap: sort the eigenvalues of L_sym
   (our choice of Laplacian) in ascending order as lambda_1..lambda_m, and take
   the c from 2 to m with the largest lambda_c - lambda_(c-1). Take the unit
   eigenvectors of the r smallest eigenvalues, and run k-means with r clusters on
   the rows of that m-by-r matrix.
8. Order the r clusters by the variance of the pooled returns of their segments
   (pooling is our choice). The ceil(r/2) clusters with the highest variance are
   the volatile regimes; with the usual r = 2 this is the higher-variance cluster.
9. On each decision day, take the last n daily SPY log returns up to and including
   that day. Find the training-window segment whose empirical distribution is
   closest in 1-Wasserstein distance. If that segment is in a volatile cluster,
   target 100% GLD; otherwise target 100% SPY. If the training window yields only
   one segment, hold SPY (our choice).
10. The look-back n is fitted once per block. For each integer n from 20 to 30,
    run the matching rule above on every day of the training window, using that
    window's segments and clusters, and earn the next session's return of the
    chosen ETF (our choice of timing). Use the n with the highest Sharpe ratio
    (mean over standard deviation of daily returns); ties go to the smallest n
    (our choice).
11. The signal is evaluated at every daily close (daily evaluation is our
    choice), and the position changes only when the chosen ETF changes.

Implementation notes
* The number of clusters r is the c of rule 7 (so m = 2 gives r = 2).
* The model is not cached: it is refitted at every decision from the same fixed
  training window, which gives the same result as fitting it once per block.
* expanding = True keeps all history. lookback = 1259 is the number of sessions
  from the start of 2015 to the first session of 2020, so the backtest starts
  there. If the data do not cover the whole training window (including the close
  before its first return), nothing is held.
* The 1-Wasserstein distance is computed from the two quantile functions, which
  in one dimension equals the integral of rule 5.
* In rule 10 the ETF returns are simple daily returns. The last training day is
  left out, because its next session lies outside the window. The first look-back
  windows may reach back before the training window; days without enough earlier
  returns are skipped.
* k-means starts from farthest points (first the first segment's row) and runs
  Lloyd iterations until the assignments stop changing. Empty clusters are
  dropped, and r in rule 8 counts the remaining ones.
* Equally close segments: the earlier one is taken. Ranks of tied returns are
  averaged.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CALM_ETF = "SPY"
VOLATILE_ETF = "GLD"
FIRST_BLOCK = 2008
BLOCK_YEARS = 4
MIN_BEFORE = 30
MIN_AFTER = 2
THRESHOLD = 4.0
LOOKBACKS = range(20, 31)
TINY_SCALE = 1e-12
TINY_DEGREE = 1e-300
MAX_KMEANS_STEPS = 100


def _segments(x: np.ndarray) -> list[np.ndarray]:
    """Split returns at variance changes (sequential Mood test); each segment sorted."""
    segments: list[np.ndarray] = []
    ranks = np.empty(x.size)
    start, count = 0, 0
    while start + count < x.size:
        new = x[start + count]
        previous = x[start:start + count]
        higher = previous > new
        equal = previous == new
        ties = int(equal.sum())
        ranks[:count] += higher + 0.5 * equal
        ranks[count] = 1.0 + (count - int(higher.sum()) - ties) + 0.5 * ties
        count += 1
        if count < MIN_BEFORE + MIN_AFTER:
            continue
        total = float(count)
        scores = np.cumsum((ranks[:count] - (total + 1.0) / 2.0) ** 2)
        m = np.arange(MIN_BEFORE, count - MIN_AFTER + 1)
        mean = m * (total ** 2 - 1.0) / 12.0
        variance = m * (total - m) * (total + 1.0) * (total ** 2 - 4.0) / 180.0
        stat = np.abs(scores[m - 1] - mean) / np.sqrt(variance)
        best = int(np.argmax(stat))
        if stat[best] > THRESHOLD:
            end = start + int(m[best])
            segments.append(np.sort(x[start:end]))
            start, count = end, 0
    segments.append(np.sort(x[start:]))
    return segments


def _wasserstein(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """1-Wasserstein distance of sorted sample(s) ``a`` (last axis) to sorted sample ``b``."""
    p, q = a.shape[-1], b.size
    cuts = np.union1d(np.arange(1, p + 1) * q, np.arange(1, q + 1) * p)
    widths = np.diff(cuts, prepend=0) / (p * q)
    return np.abs(a[..., (cuts - 1) // q] - b[(cuts - 1) // p]) @ widths


def _kmeans(points: np.ndarray, k: int) -> np.ndarray:
    """Cluster label of each row, with a deterministic farthest-point start."""
    chosen = [0]
    nearest = ((points - points[0]) ** 2).sum(axis=1)
    while len(chosen) < k:
        pick = int(np.argmax(nearest))
        chosen.append(pick)
        nearest = np.minimum(nearest, ((points - points[pick]) ** 2).sum(axis=1))
    centres = points[chosen].copy()
    labels = np.full(len(points), -1)
    for _ in range(MAX_KMEANS_STEPS):
        distance = ((points[:, None, :] - centres[None, :, :]) ** 2).sum(axis=2)
        updated = np.argmin(distance, axis=1)
        if np.array_equal(updated, labels):
            break
        labels = updated
        for c in range(k):
            members = labels == c
            if members.any():
                centres[c] = points[members].mean(axis=0)
    return labels


def _volatile_segments(segments: list[np.ndarray]) -> np.ndarray:
    """True for each segment that belongs to a volatile cluster (needs 2+ segments)."""
    m = len(segments)
    distance = np.zeros((m, m))
    for i in range(m):
        for j in range(i + 1, m):
            distance[i, j] = distance[j, i] = float(_wasserstein(segments[i], segments[j]))

    neighbour = min(math.ceil(math.sqrt(m)), m - 1)
    # Position 0 of each sorted row is the segment itself.
    scale = np.maximum(np.sort(distance, axis=1)[:, neighbour], TINY_SCALE)
    affinity = np.exp(-(distance ** 2) / np.outer(scale, scale))
    np.fill_diagonal(affinity, 0.0)
    degree = affinity.sum(axis=1)
    inverse = 1.0 / np.sqrt(np.maximum(degree, TINY_DEGREE))
    laplacian = (np.diag(degree) - affinity) * inverse[:, None] * inverse[None, :]

    values, vectors = np.linalg.eigh(laplacian)
    r = int(np.argmax(np.diff(values))) + 2
    labels = _kmeans(vectors[:, :r], r)

    clusters = [int(c) for c in np.unique(labels)]
    variance = {c: float(np.var(np.concatenate([segments[i] for i in np.flatnonzero(labels == c)])))
                for c in clusters}
    ranked = sorted(clusters, key=lambda c: variance[c], reverse=True)
    volatile = ranked[:math.ceil(len(clusters) / 2)]
    return np.isin(labels, volatile)


def _best_lookback(x: np.ndarray, calm: np.ndarray, stressed: np.ndarray, first: int, last: int,
                   segments: list[np.ndarray], volatile: np.ndarray) -> int:
    """The n with the highest in-window Sharpe ratio of the switching rule."""
    best_n, best_sharpe = LOOKBACKS[0], -math.inf
    for n in LOOKBACKS:
        days = np.arange(max(first, n - 1), last)
        windows = np.sort(x[days[:, None] + np.arange(1 - n, 1)], axis=1)
        distance = np.column_stack([_wasserstein(windows, s) for s in segments])
        in_volatile = volatile[np.argmin(distance, axis=1)]
        earned = np.where(in_volatile, stressed[days + 1], calm[days + 1])
        spread = float(earned.std(ddof=1))
        if spread <= 0.0:
            continue
        sharpe = float(earned.mean()) / spread
        if sharpe > best_sharpe:
            best_n, best_sharpe = n, sharpe
    return best_n


class Strategy(BaseStrategy):
    universe = ["SPY", "GLD"]
    rebalance = "D"
    lookback = 1259
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        year = ctx.date.year
        block_start = FIRST_BLOCK + BLOCK_YEARS * ((year - FIRST_BLOCK) // BLOCK_YEARS)
        train_start = block_start - BLOCK_YEARS
        if prices.index[0].year >= train_start:
            return {CALM_ETF: 0.0, VOLATILE_ETF: 0.0}

        spy = prices[CALM_ETF].to_numpy(dtype=float)
        gld = prices[VOLATILE_ETF].to_numpy(dtype=float)
        x = np.diff(np.log(spy))
        years = prices.index[1:].year.to_numpy()
        train = np.flatnonzero((years >= train_start) & (years < block_start))
        first, last = int(train[0]), int(train[-1])

        target = CALM_ETF
        segments = _segments(x[first:last + 1])
        if len(segments) > 1:
            volatile = _volatile_segments(segments)
            calm_returns = spy[1:] / spy[:-1] - 1.0
            gold_returns = gld[1:] / gld[:-1] - 1.0
            n = _best_lookback(x, calm_returns, gold_returns, first, last, segments, volatile)
            recent = np.sort(x[-n:])
            distance = [float(_wasserstein(recent, s)) for s in segments]
            if volatile[int(np.argmin(distance))]:
                target = VOLATILE_ETF

        if set(ctx.holdings) == {target}:
            return None
        return {t: (1.0 if t == target else 0.0) for t in self.universe}
