"""Minimum-variance portfolio of fundamentals-clustered sectors ("Learned Sectors").

Paper: Weerawarana, R., Zhu, Y. and He, Y. (2019), "Learned Sectors: A
fundamentals-driven sector reclassification project". arXiv:1906.03935

Rules (meta.json "rules"):
1. On the last session of each month, the eligible stocks are the S&P 500
   members on that date that have an annual filing made before the date with
   total assets reported, and an adjusted close on each of the last 253 sessions
   (our choice).
2. For each eligible stock, take 15 figures from its most recent filed fiscal
   year: assets, cash, receivables, inventory, revenue, cogs, gross_profit,
   operating_cash_flow, operating_income, depreciation, interest_expense,
   non-operating income, income_tax, advertising and rnd. Non-operating income is
   pretax_income minus operating_income plus interest_expense. A missing
   gross_profit is revenue minus cogs when both exist. Any other missing figure,
   including a non-operating income that cannot be computed, is set to 0 (our
   choice).
3. Use the 15 figures as raw dollar amounts, with no scaling, logs or ratios. The
   distance between two companies is the Euclidean distance between their
   15-figure vectors.
4. Cluster the stocks bottom-up (agglomerative hierarchical clustering) with
   complete linkage, where the distance between two groups is the largest
   distance between any pair of their members. Stop when 17 groups remain; these
   are the sectors.
5. Inside each sector, weight each stock in proportion to its share price: its
   adjusted close on the decision date divided by the sum of those closes over
   the sector's members.
6. For each sector, build a basket price series over the last 253 sessions as the
   sum over members of the decision-date within-sector weight times the member's
   adjusted close on that session (holding the weights fixed over the window is
   our choice). Take the 252 daily log returns and compute the 17 by 17 sample
   covariance matrix (the 252-session lookback is our choice).
7. Find the sector weights that minimise portfolio variance under this
   covariance matrix, with all weights zero or positive and summing to 1. There
   are no caps, return forecasts or other constraints.
8. Each stock's target weight is its within-sector price weight times its
   sector's minimum-variance weight. The portfolio is long only and fully
   invested; all other stocks have weight 0.
9. Recompute sectors, basket weights and sector weights once a month. The
   decision is made on the last session of the month and traded at the next
   close, which is the first trading day of the new month. There is no separate
   mid-month trade.

Implementation notes
* Non-operating income "cannot be computed" when any of pretax_income,
  operating_income or interest_expense is missing; it is then 0.
* Eligible tickers are sorted alphabetically. When two pairs of groups are
  equally close, the pair with the lowest indices is merged first.
* Complete linkage uses the update d(new, k) = max(d(i, k), d(j, k)).
  Single-stock sectors are kept as they are.
* The minimum-variance problem is solved with a deterministic primal active-set
  method on the covariance matrix divided by its mean diagonal. Sector weights
  below 1e-6 are set to 0 and the rest renormalised.
* If fewer than 100 stocks are eligible, nothing is held (a guard for too little
  data, from the extraction notes).
* The engine's forced first decision is not a month-end; the same rules are
  applied on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SESSIONS = 253
SECTORS = 17
MIN_ELIGIBLE = 100
MIN_SECTOR_WEIGHT = 1e-6
SOLVER_TOL = 1e-12
SOLVER_MAX_ITER = 1000
FIGURES = [
    "assets", "cash", "receivables", "inventory", "revenue", "cogs", "gross_profit",
    "operating_cash_flow", "operating_income", "depreciation", "interest_expense",
    "non_operating_income", "income_tax", "advertising", "rnd",
]


def _figure_table(ctx: Context, tickers: list[str]) -> np.ndarray:
    """The 15 figures of the latest fiscal year, one row per ticker, in raw dollars."""
    items = [f for f in FIGURES if f != "non_operating_income"] + ["pretax_income"]
    table = pd.DataFrame({item: ctx.accounts.annual(item).loc[0] for item in items}).reindex(tickers)
    table["gross_profit"] = table["gross_profit"].fillna(table["revenue"] - table["cogs"])
    table["non_operating_income"] = table["pretax_income"] - table["operating_income"] + table["interest_expense"]
    return table[FIGURES].fillna(0.0).to_numpy(dtype=float)


def _complete_linkage(points: np.ndarray, groups: int) -> np.ndarray:
    """Agglomerative clustering; each label is the lowest row index in its group."""
    diff = points[:, None, :] - points[None, :, :]
    distance = np.sqrt(np.einsum("ijk,ijk->ij", diff, diff))
    np.fill_diagonal(distance, np.inf)
    count = len(points)
    labels = np.arange(count)
    for _ in range(count - groups):
        # The first minimum in row-major order has the lowest indices, with i < j.
        i, j = divmod(int(np.argmin(distance)), count)
        merged = np.maximum(distance[i], distance[j])
        merged[i] = np.inf
        merged[j] = np.inf
        distance[i, :] = merged
        distance[:, i] = merged
        distance[j, :] = np.inf
        distance[:, j] = np.inf
        labels[labels == j] = i
    return labels


def _min_variance(cov: np.ndarray) -> np.ndarray:
    """Long-only, fully invested minimum-variance weights (primal active-set method)."""
    scaled = cov / np.mean(np.diag(cov))
    weights = np.zeros(len(scaled))
    start = int(np.argmin(np.diag(scaled)))
    weights[start] = 1.0
    free = [start]
    for _ in range(SOLVER_MAX_ITER):
        size = len(free)
        system = np.ones((size + 1, size + 1))
        system[:size, :size] = scaled[np.ix_(free, free)]
        system[size, size] = 0.0
        rhs = np.zeros(size + 1)
        rhs[size] = 1.0
        target = np.linalg.lstsq(system, rhs, rcond=None)[0][:size]
        current = weights[free]
        if target.min() >= 0.0:
            weights[free] = target
            gradient = scaled @ weights
            level = float(weights @ gradient)
            gradient[free] = np.inf
            entering = int(np.argmin(gradient))
            if gradient[entering] >= level - SOLVER_TOL:
                break
            free.append(entering)
        else:
            # Move towards the target until the first weight reaches zero, then drop it.
            blocking = np.flatnonzero(target < 0.0)
            steps = current[blocking] / (current[blocking] - target[blocking])
            first = int(np.argmin(steps))
            weights[free] = current + steps[first] * (target - current)
            leaving = free[int(blocking[first])]
            weights[leaving] = 0.0
            free.remove(leaving)
    weights[weights < MIN_SECTOR_WEIGHT] = 0.0
    return weights / weights.sum()


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = SESSIONS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < SESSIONS:
            return {}
        window = prices.iloc[-SESSIONS:]
        complete = window.notna().all()
        assets = ctx.accounts.annual("assets").loc[0].reindex(prices.columns)
        eligible = complete & assets.notna()
        tickers = sorted(eligible[eligible].index)
        if len(tickers) < MIN_ELIGIBLE:
            return {}

        labels = _complete_linkage(_figure_table(ctx, tickers), SECTORS)
        closes = window[tickers].to_numpy(dtype=float)
        last = closes[-1]

        # Price weights within each sector: one column per sector.
        members = labels[:, None] == np.unique(labels)[None, :]
        within = members * last[:, None]
        within = within / within.sum(axis=0)

        baskets = closes @ within
        returns = np.diff(np.log(baskets), axis=0)
        sector_weights = _min_variance(np.cov(returns, rowvar=False))

        stock_weights = within @ sector_weights
        return {t: float(w) for t, w in zip(tickers, stock_weights) if w > 0.0}
