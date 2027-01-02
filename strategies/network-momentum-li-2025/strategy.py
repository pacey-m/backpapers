"""Network momentum trend following with lead-lag graphs (classical DTW).

Paper: Li, L. and Ferreira, W. (2025), "Follow the Leader: Enhancing Systematic
Trend-Following Using Network Momentum", arXiv:2501.07135.

Rules (meta.json "rules"):
1. Universe: N = 19 futures (ZL, ZM, YO, KE, KT, ZW, ZC, CJ, TT, CL, BZ, NG, NQ,
   ES, PA, PL, HG, SI, GC). Every signal is recomputed at each daily close using
   only data up to that close.
2. Take daily simple returns of the back-adjusted series. sigma_t is their
   exponentially weighted standard deviation with span 22 sessions (including
   day t). d_t = return_t / sigma_t; the scaled price is the running sum of d.
   The first 22 values of d are discarded as warm-up.
3. For k = 1..6: R_k = EWMA(scaled price, 1/2^k) - EWMA(scaled price, 1/(3*2^k)),
   both recursive (adjust=False). Divide R_k by
   s_k = sqrt(b^2/(1-b^2) + a^2/(1-a^2) - 2ab/(1-ab)), a = 1 - 1/2^k,
   b = 1 - 1/(3*2^k).
4. For each market take the last 132 values of d, standardised within the window.
   For every pair (i, j), i before j, run classical DTW (i as X, j as Y),
   absolute-difference cost, steps (1,0), (0,1), (1,1), from (1,1) to (132,132),
   no warping-window limit.
5. V[i,j] = mode of (index in Y - index in X) over the optimal path (positive:
   i leads j); V[j,i] = -V[i,j]; zero diagonal. Among tied modes take the
   smallest absolute value, and 0 if +x and -x tie.
6. With the rows of V as node features, find the symmetric, non-negative,
   zero-diagonal A minimising trace(V'(D - A)V) - alpha sum_i log((A1)_i)
   + beta sum A^2. One graph from the single 132-day window.
7. A_norm = D^(-1/2) A D^(-1/2). Network momentum of market m at speed k is
   sum over n != m of A_norm[m,n] times the scaled R_k of n. No rescaling.
8. r(x) = c x exp(-x^2), c = 5^(3/4). The signal is the mean of r over the six
   speeds.
9. Weight of m = (1/19) signal_m 0.10 / (sigma_m sqrt(252)). If the absolute
   weights sum to more than 2, scale them all down to 2.
10. alpha, beta from {0.001, 0.01, 0.1, 1, 10, 100}^2: highest annualised net
    Sharpe in sample, from the first session with a valid signal to the last
    session of 2017. Return on s = sum w(s-2) r(s) - 0.0003 sum |w(s-1) - w(s-2)|.
    Chosen once, never revised; ties go to the smallest alpha*beta. No position
    before the last session of 2017.
11. From the last session of 2017 on, rebalance every session (traded at t+1).

Implementation notes
* A(alpha, beta) = sqrt(alpha/beta) A'(alpha*beta), and rule 7 removes the scale,
  so the 36 pairs are 11 strategies, one per alpha*beta (solved with alpha = 1).
* The search result is memoised, keyed on the exact in-sample prices. It is a
  pure function of those prices, so the output does not depend on which date is
  called first. Without the memo every decision would repeat the whole search.
* The graph problem is strictly convex in the degrees and is solved by a
  primal-dual interior-point method, on distances divided by their mean (this
  only rescales A). Inactive edges end up negligibly small rather than exactly 0.
* sigma uses pandas' default ewm weighting (adjust=True). The window is
  standardised with the population standard deviation (ddof=0).
* The first 22 values of d are those of each market's first 22 daily returns.
* A market without 132 finite values of d in the window, or with sigma = 0, gets
  weight 0 and is left out of that day's graph. N stays 19 in rule 9.
* DTW backtracking ties: diagonal first, then back in X, then back in Y.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = [
    "ZL=F", "ZM=F", "YO=F", "KE=F", "KT=F", "ZW=F", "ZC=F", "CJ=F", "TT=F", "CL=F",
    "BZ=F", "NG=F", "NQ=F", "ES=F", "PA=F", "PL=F", "HG=F", "SI=F", "GC=F",
]
VOL_SPAN = 22
WARMUP = 22
SPEEDS = (1, 2, 3, 4, 5, 6)
SLOW_RATIO = 3.0
LAG_WINDOW = 132
RESPONSE_SCALE = 5.0 ** 0.75
TARGET_VOL = 0.10
MAX_GROSS = 2.0
SEARCH_COST = 0.0003
PRODUCTS = tuple(10.0 ** e for e in range(-6, 5))  # distinct alpha*beta, ascending
LAST_IN_SAMPLE_YEAR = 2017
MAX_ITERATIONS = 100


def oscillator_scale(k: int) -> float:
    """Standard deviation of R_k for unit-variance independent changes."""
    a = 1.0 - 1.0 / 2.0 ** k
    b = 1.0 - 1.0 / (SLOW_RATIO * 2.0 ** k)
    return math.sqrt(b * b / (1.0 - b * b) + a * a / (1.0 - a * a) - 2.0 * a * b / (1.0 - a * b))


def features(prices: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Returns, d, sigma (sessions x markets) and oscillators (sessions x markets x speeds).

    Every value at row t uses rows up to t only.
    """
    returns = prices / prices.shift(1) - 1.0
    returns = returns.where(np.isfinite(returns))
    sigma = returns.ewm(span=VOL_SPAN).std()
    warm = returns.notna().cumsum() > WARMUP
    d = returns / sigma
    d = d.where(np.isfinite(d) & warm)
    level = d.fillna(0.0).cumsum().where(warm)
    oscillators = []
    for k in SPEEDS:
        fast = level.ewm(alpha=1.0 / 2.0 ** k, adjust=False).mean()
        slow = level.ewm(alpha=1.0 / (SLOW_RATIO * 2.0 ** k), adjust=False).mean()
        oscillators.append((fast - slow).to_numpy() / oscillator_scale(k))
    return returns.to_numpy(), d.to_numpy(), sigma.to_numpy(), np.stack(oscillators, axis=2)


def lead_lag(series: np.ndarray) -> np.ndarray:
    """Matrix V of modal DTW lags between the columns of ``series``."""
    n, nodes = series.shape
    rows, cols = np.triu_indices(nodes, 1)
    pairs = len(rows)
    pair = np.arange(pairs)
    x = series[:, rows]
    y = series[:, cols]
    width = n + 1

    # Accumulated cost, padded by one row and column; one anti-diagonal at a time.
    cost = np.full((width * width, pairs), np.inf)
    cost[0] = 0.0
    for total in range(2 * n - 1):
        i = np.arange(max(0, total - n + 1), min(total, n - 1) + 1)
        j = total - i
        cell = (i + 1) * width + j + 1
        best = np.minimum(cost.take(cell - width - 1, axis=0), cost.take(cell - width, axis=0))
        best = np.minimum(best, cost.take(cell - 1, axis=0))
        cost[cell] = np.abs(x.take(i, axis=0) - y.take(j, axis=0)) + best

    # Backtrack all pairs together, counting the lags on each path.
    i = np.full(pairs, n)
    j = np.full(pairs, n)
    counts = np.zeros((pairs, 2 * n - 1), dtype=np.int64)
    counts[pair, n - 1] = 1
    while True:
        moving = (i > 1) | (j > 1)
        if not moving.any():
            break
        diagonal = cost[(i - 1) * width + j - 1, pair]
        back_x = cost[(i - 1) * width + j, pair]
        back_y = cost[i * width + j - 1, pair]
        take_diagonal = (diagonal <= back_x) & (diagonal <= back_y)
        take_x = ~take_diagonal & (back_x <= back_y)
        i = i - (moving & (take_diagonal | take_x))
        j = j - (moving & ~take_x)
        counts[pair, j - i + n - 1] += moving

    lags = np.arange(-(n - 1), n)
    tied = counts == counts.max(axis=1, keepdims=True)
    smallest = np.where(tied, np.abs(lags), n).min(axis=1)
    plus = tied[pair, n - 1 + smallest]
    minus = tied[pair, n - 1 - smallest]
    mode = np.where(plus & minus, 0, np.where(plus, smallest, -smallest))

    v = np.zeros((nodes, nodes))
    v[rows, cols] = mode
    v[cols, rows] = -mode
    return v


def learn_graphs(v: np.ndarray, products: tuple[float, ...]) -> np.ndarray:
    """Adjacency matrices (products x nodes x nodes), alpha = 1 and beta = product.

    Over edges i<j: minimise sum w Z - sum_i log(degree_i) + 2 beta sum w^2, w >= 0.
    Each product is iterated independently of the others.
    """
    nodes = len(v)
    rows, cols = np.triu_indices(nodes, 1)
    edges = len(rows)
    distance = ((v[rows] - v[cols]) ** 2).sum(axis=1)
    unit = max(float(distance.mean()), 1.0)
    z = distance / unit
    count = len(products)
    beta = np.array(products) / unit ** 2
    quad = 4.0 * beta[:, None]
    incidence = np.zeros((nodes, edges))
    incidence[rows, np.arange(edges)] = 1.0
    incidence[cols, np.arange(edges)] = 1.0
    node = np.arange(nodes)

    w = np.full((count, edges), 1.0 / (nodes - 1))
    slack = np.ones((count, edges))    # multipliers of w >= 0
    u = np.ones((count, nodes))        # dual variables, 1 / degree at the optimum
    step = np.ones(count)
    gap_tol = np.clip(1e-3 * beta, 1e-15, 1e-11)
    residual_tol = np.clip(1e-2 * beta, 1e-14, 1e-10)

    for _ in range(MAX_ITERATIONS):
        degree = w @ incidence.T
        residual = z + quad * w - u @ incidence - slack
        gap = (slack * w).mean(axis=1)
        done = (
            (np.abs(residual).max(axis=1) <= residual_tol)
            & (np.abs(u * degree - 1.0).max(axis=1) <= 1e-9)
            & (gap <= gap_tol)
        )
        if done.all():
            break
        target = np.maximum(np.where(step < 0.3, 0.5, 0.1) * gap, 0.1 * gap_tol)[:, None]
        diag = quad + slack / w
        rhs = -(z + quad * w - (1.0 / degree) @ incidence - target / w)
        # Newton system (diag + B' (u/degree) B) dw = rhs, solved on the nodes (Woodbury).
        schur = (incidence[None, :, :] / diag[:, None, :]) @ incidence.T
        schur[:, node, node] += degree / u
        y = np.linalg.solve(schur, ((rhs / diag) @ incidence.T)[:, :, None])[:, :, 0]
        dw = (rhs - y @ incidence) / diag
        du = 1.0 / degree - u - (u / degree) * (dw @ incidence.T)
        dslack = target / w - slack - slack / w * dw
        step = np.ones(count)
        for value, change in ((w, dw), (slack, dslack), (u, du)):
            shrink = (-change / value).max(axis=1)
            step = np.minimum(step, 0.99 / np.maximum(shrink, 0.99))
        step = np.where(done, 0.0, step)
        w = w + step[:, None] * dw
        slack = slack + step[:, None] * dslack
        u = u + step[:, None] * du

    adjacency = np.zeros((count, nodes, nodes))
    adjacency[:, rows, cols] = w
    adjacency[:, cols, rows] = w
    return adjacency


def target_weights(
    t: int, products: tuple[float, ...], d: np.ndarray, sigma: np.ndarray, oscillators: np.ndarray
) -> np.ndarray | None:
    """Weights (products x markets) at row t, or None if there is no valid signal."""
    if t < LAG_WINDOW - 1:
        return None
    window = d[t - LAG_WINDOW + 1 : t + 1]
    spread = window.std(axis=0)
    valid = np.isfinite(window).all(axis=0) & (spread > 0.0) & np.isfinite(sigma[t]) & (sigma[t] > 0.0)
    live = np.flatnonzero(valid)
    if len(live) < 2:
        return None

    series = (window[:, live] - window[:, live].mean(axis=0)) / spread[live]
    adjacency = learn_graphs(lead_lag(series), products)
    inverse_root = 1.0 / np.sqrt(adjacency.sum(axis=2))
    normalised = adjacency * inverse_root[:, :, None] * inverse_root[:, None, :]

    momentum = normalised @ oscillators[t, live, :]
    signal = (RESPONSE_SCALE * momentum * np.exp(-momentum ** 2)).mean(axis=2)
    weights = np.zeros((len(products), d.shape[1]))
    weights[:, live] = signal * TARGET_VOL / (len(UNIVERSE) * sigma[t, live] * math.sqrt(252.0))

    gross = np.abs(weights).sum(axis=1, keepdims=True)
    cap = MAX_GROSS * (1.0 - 1e-12)
    return weights / np.maximum(gross / cap, 1.0)


def search_product(prices: pd.DataFrame) -> float | None:
    """The alpha*beta with the best net Sharpe ratio on ``prices`` (all in sample)."""
    returns, d, sigma, oscillators = features(prices)
    sessions = len(prices)
    weights = np.zeros((sessions, len(PRODUCTS), prices.shape[1]))
    first = None
    for t in range(LAG_WINDOW - 1, sessions):
        day = target_weights(t, PRODUCTS, d, sigma, oscillators)
        if day is None:
            continue
        weights[t] = day
        if first is None:
            first = t
    if first is None or sessions - first < 3:
        return None

    first = max(first, 2)
    held = weights[first - 2 : sessions - 2]
    following = weights[first - 1 : sessions - 1]
    earned = (held * np.nan_to_num(returns[first:])[:, None, :]).sum(axis=2)
    net = earned - SEARCH_COST * np.abs(following - held).sum(axis=2)
    deviation = net.std(axis=0, ddof=1)
    sharpe = np.where(deviation > 0.0, net.mean(axis=0) / np.where(deviation > 0.0, deviation, 1.0), -np.inf)
    sharpe = sharpe * math.sqrt(252.0)
    best = int(np.flatnonzero(sharpe >= sharpe.max() - 1e-9)[0])
    return PRODUCTS[best]


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "D"
    lookback = WARMUP + LAG_WINDOW + 1
    expanding = True

    def __init__(self) -> None:
        # Memo of the one-off in-sample search: {in-sample prices: alpha*beta}.
        self._search: dict[bytes, float | None] = {}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}
        year = ctx.date.year
        last_of_sample = year == LAST_IN_SAMPLE_YEAR and ctx.date.month == 12 and ctx.is_month_end
        if year < LAST_IN_SAMPLE_YEAR or (year == LAST_IN_SAMPLE_YEAR and not last_of_sample):
            return flat

        table = prices[self.universe]
        product = self._chosen_product(table[table.index.year <= LAST_IN_SAMPLE_YEAR])
        if product is None:
            return flat

        _, d, sigma, oscillators = features(table)
        target = target_weights(len(table) - 1, (product,), d, sigma, oscillators)
        if target is None:
            return flat
        return {ticker: float(weight) for ticker, weight in zip(self.universe, target[0])}

    def _chosen_product(self, in_sample: pd.DataFrame) -> float | None:
        key = in_sample.to_numpy().tobytes()
        if key not in self._search:
            self._search[key] = search_product(in_sample)
        return self._search[key]
