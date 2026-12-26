"""Market-hedged hierarchical risk parity with a sparse dependence network.

Paper: Muthu, J. (2026), "Portfolio Optimisation with Causal Networks",
arXiv:2611.39911. https://arxiv.org/abs/2611.39911

Rules (meta.json "rules"):
1. Decide at the last session of each month. All inputs use the 253 most recent
   daily closes up to and including that date, giving 252 daily returns.
2. The stock set is every S&P 500 member on the decision date that has a valid
   close on all 253 sessions. SPY is not part of the stock set. Stocks are
   indexed in alphabetical ticker order. N is their number.
3. Compute daily log returns for the N stocks. Standardise each stock's 252
   returns to mean 0 and standard deviation 1.
4. Compute the Ledoit-Wolf shrunk covariance of the standardised returns,
   shrinking towards a scaled identity. With T = 252, S = X'X/T,
   mu = trace(S)/N, d2 = ||S - mu*I||_F^2 / N,
   b2 = min(d2, (1/T^2) * sum over t of ||x_t x_t' - S||_F^2 / N) and
   delta = b2/d2, the estimate is delta*mu*I + (1 - delta)*S.
5. Invert this estimate to get P, and form partial correlations
   r_ij = -P_ij / sqrt(P_ii * P_jj).
6. Build the network matrix M: keep the 6.5% of unordered stock pairs with the
   largest |r_ij| (the number kept is 0.065 * N * (N - 1) / 2, rounded). Keep
   their signed values in both M_ij and M_ji. Set every other entry, including
   the diagonal, to 0.
7. The distance between stocks i and j is the Euclidean distance between rows i
   and j of M.
8. Run single-linkage hierarchical clustering on these distances. Take the
   dendrogram's leaf order as the stock ordering, with the lower-numbered child
   cluster placed first at each merge.
9. Build the market-removed covariance from the unstandardised log returns. The
   market return each day is the equal-weight mean of the N stock returns.
   Regress each stock on it with an intercept, and take the sample covariance
   (divisor T - 1) of the residuals.
10. Recursive bisection: start with weight 1 on every stock and the full ordered
    list. Split each list of more than one stock into its first floor(n/2)
    stocks and the rest.
11. For each half, the cluster variance is w'Cw, where C is the block of the
    market-removed covariance for that half and w are inverse-variance weights
    from the diagonal of C, normalised to sum to 1.
12. Multiply the weights in the first half by a = 1 - V1/(V1 + V2) and those in
    the second half by 1 - a. Repeat on each half until single stocks remain.
    The stock weights are all non-negative and sum to 1.
13. Hedge: compute the daily simple returns, over the same 252 sessions, of a
    portfolio holding these stock weights constant. Regress them on SPY's daily
    simple returns (with intercept) to get beta. Set the SPY weight to minus
    beta, with beta limited to the range 0 to 1.
14. Hold the stock and SPY weights until the next month-end. Stocks not in the
    stock set get weight 0.

Implementation notes
* A valid close is finite and positive. Stocks with zero return variance in the
  window are dropped. With fewer than 20 eligible stocks (or without a full
  window of SPY closes) every weight is zero.
* Standardisation uses the population standard deviation (divisor T), so that
  S = X'X/T has a unit diagonal.
* The Ledoit-Wolf sum uses the identity
  sum_t ||x_t x_t' - S||_F^2 = sum_t (x_t'x_t)^2 - T * ||S||_F^2.
* Single linkage: a minimum spanning tree (Prim), whose edges are merged in
  ascending distance with union-find. Ties go to the lower stock indices.
  Leaves are clusters 0..N-1 and the k-th merge creates cluster N+k.
* Cluster variances are floored at 1e-12. The full residual covariance is
  singular, but it is never inverted.
* The engine's forced first decision is not a month-end; the same calculation is
  applied to the 253 closes ending there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
CLOSES = 253
DENSITY = 0.065
MIN_STOCKS = 20
VAR_FLOOR = 1e-12


def partial_correlations(x: np.ndarray) -> np.ndarray:
    """Partial correlations from the Ledoit-Wolf covariance of standardised returns."""
    t, n = x.shape
    s = x.T @ x / t
    identity = np.eye(n)
    mu = float(np.trace(s)) / n
    d2 = float(((s - mu * identity) ** 2).sum()) / n
    row_norms = (x ** 2).sum(axis=1)
    spread = float((row_norms ** 2).sum()) - t * float((s ** 2).sum())
    b2 = min(d2, spread / t ** 2 / n)
    delta = b2 / d2 if d2 > 0.0 else 1.0
    precision = np.linalg.inv(delta * mu * identity + (1.0 - delta) * s)
    precision = (precision + precision.T) / 2.0
    scale = np.sqrt(np.diag(precision))
    return -precision / np.outer(scale, scale)


def network_distances(partial: np.ndarray) -> np.ndarray:
    """Euclidean distances between the rows of the sparse network matrix M."""
    n = partial.shape[0]
    rows, cols = np.triu_indices(n, k=1)
    values = partial[rows, cols]
    keep = int(round(DENSITY * n * (n - 1) / 2))
    top = np.argsort(-np.abs(values), kind="stable")[:keep]
    network = np.zeros((n, n))
    network[rows[top], cols[top]] = values[top]
    network[cols[top], rows[top]] = values[top]
    gram = network @ network.T
    gram = (gram + gram.T) / 2.0
    norms = np.diag(gram)
    squared = norms[:, None] + norms[None, :] - 2.0 * gram
    return np.sqrt(np.maximum(squared, 0.0))


def spanning_tree(dist: np.ndarray) -> list[tuple[float, int, int]]:
    """Prim's minimum spanning tree as (distance, lower index, higher index) edges."""
    n = dist.shape[0]
    nodes = np.arange(n)
    in_tree = np.zeros(n, dtype=bool)
    in_tree[0] = True
    best_dist = dist[0].copy()
    best_from = np.zeros(n, dtype=int)
    best_key = nodes.copy()  # lo * n + hi of each node's best edge
    edges: list[tuple[float, int, int]] = []
    for _ in range(n - 1):
        candidates = np.where(in_tree, np.inf, best_dist)
        smallest = candidates.min()
        tied = np.flatnonzero((candidates == smallest) & ~in_tree)
        v = int(tied[np.argmin(best_key[tied])])
        u = int(best_from[v])
        edges.append((float(smallest), min(u, v), max(u, v)))
        in_tree[v] = True
        key = np.minimum(nodes, v) * n + np.maximum(nodes, v)
        closer = (dist[v] < best_dist) | ((dist[v] == best_dist) & (key < best_key))
        update = closer & ~in_tree
        best_dist = np.where(update, dist[v], best_dist)
        best_from = np.where(update, v, best_from)
        best_key = np.where(update, key, best_key)
    return edges


def leaf_order(dist: np.ndarray) -> list[int]:
    """Single-linkage dendrogram leaf order, lower-numbered child first."""
    n = dist.shape[0]
    parent = list(range(n))
    cluster_id = list(range(n))
    members = [[i] for i in range(n)]

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for k, (_, i, j) in enumerate(sorted(spanning_tree(dist))):
        first, second = find(i), find(j)
        if cluster_id[first] > cluster_id[second]:
            first, second = second, first
        members[first] = members[first] + members[second]
        parent[second] = first
        cluster_id[first] = n + k
    return members[find(0)]


def residual_covariance(returns: np.ndarray) -> np.ndarray:
    """Sample covariance of residuals from the equal-weight market regression."""
    market = returns.mean(axis=1)
    market = market - market.mean()
    centred = returns - returns.mean(axis=0)
    market_ss = float(market @ market)
    betas = market @ centred / market_ss if market_ss > 0.0 else np.zeros(returns.shape[1])
    residuals = centred - np.outer(market, betas)
    return residuals.T @ residuals / (returns.shape[0] - 1)


def cluster_variance(cov: np.ndarray, items: list[int]) -> float:
    """Variance of a cluster under inverse-variance weights."""
    block = cov[np.ix_(items, items)]
    inverse = 1.0 / np.maximum(np.diag(block), VAR_FLOOR)
    w = inverse / inverse.sum()
    return max(float(w @ block @ w), VAR_FLOOR)


def recursive_bisection(cov: np.ndarray, order: list[int]) -> np.ndarray:
    """Hierarchical risk parity weights for the ordered stocks."""
    weights = np.ones(len(order))
    pending = [order]
    while pending:
        items = pending.pop()
        if len(items) < 2:
            continue
        half = len(items) // 2
        left, right = items[:half], items[half:]
        left_var = cluster_variance(cov, left)
        right_var = cluster_variance(cov, right)
        alpha = 1.0 - left_var / (left_var + right_var)
        weights[left] *= alpha
        weights[right] *= 1.0 - alpha
        pending.extend([left, right])
    return weights


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-CLOSES:]
        if len(window) < CLOSES or HEDGE not in window.columns:
            return {}
        spy = window[HEDGE].to_numpy(dtype=float)
        if not bool(np.all(np.isfinite(spy) & (spy > 0.0))):
            return {}

        tickers = sorted(t for t in window.columns if t != HEDGE)
        closes = window[tickers].to_numpy(dtype=float)
        valid = np.all(np.isfinite(closes) & (closes > 0.0), axis=0)
        tickers = [t for t, ok in zip(tickers, valid) if ok]
        closes = closes[:, valid]

        log_returns = np.diff(np.log(closes), axis=0)
        varying = log_returns.std(axis=0) > 0.0
        tickers = [t for t, ok in zip(tickers, varying) if ok]
        closes = closes[:, varying]
        log_returns = log_returns[:, varying]
        if len(tickers) < MIN_STOCKS:
            return {}

        standardised = (log_returns - log_returns.mean(axis=0)) / log_returns.std(axis=0)
        distances = network_distances(partial_correlations(standardised))
        order = leaf_order(distances)
        stock_weights = recursive_bisection(residual_covariance(log_returns), order)

        stock_returns = closes[1:] / closes[:-1] - 1.0
        portfolio = stock_returns @ stock_weights
        spy_returns = spy[1:] / spy[:-1] - 1.0
        spy_centred = spy_returns - spy_returns.mean()
        spy_ss = float(spy_centred @ spy_centred)
        beta = float(spy_centred @ (portfolio - portfolio.mean())) / spy_ss if spy_ss > 0.0 else 0.0
        beta = min(max(beta, 0.0), 1.0)

        target = {t: float(w) for t, w in zip(tickers, stock_weights)}
        target[HEDGE] = -beta
        return target
