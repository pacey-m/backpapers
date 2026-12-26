"""Stock selection by matching macroeconomic patterns.

Paper: Sajadi, S. M. A., Barak, S. and Fereydooni, A. (2026), "Online Portfolio
Selection Using Macroeconomic Pattern Matching", Journal of Economic Dynamics
and Control. doi:10.1016/j.jedc.2026.105480

Rules (meta.json "rules"):
1. Decide at the last session of each month, using the last 500 sessions of daily
   data up to and including that date (fewer if less is available, but at least
   400; otherwise hold cash).
2. Forward-fill missing values of the signal series. Build six daily macro
   factors: (1) change in ^TNX (rate level); (2) change in ^TNX minus ^IRX (term
   slope); (3) HYG return minus IEF return (credit conditions); (4) TIP return
   minus IEF return (inflation expectations); (5) USO return (oil); (6) UUP
   return (US dollar). Divide each factor by its standard deviation over the
   window, without removing the mean.
3. Eligible stocks are the S&P 500 members on the decision date with a price on
   at least 98% of the window's sessions, including the first and the decision
   date. Forward-fill their gaps and use simple daily returns.
4. Screening: for each eligible stock and each factor f separately, run an OLS
   regression of the stock's daily return on a constant, max(f, 0) and
   min(f, 0), giving an upside beta and a downside beta. The stock's asymmetry
   score is the mean over the six factors of the absolute difference between the
   two betas. Keep the 100 stocks with the highest score.
5. Grouping: compute the correlation matrix of the 100 stocks' daily returns
   over the last 252 sessions. Apply average-linkage agglomerative clustering
   with distance sqrt(0.5 * (1 - correlation)) until 10 clusters remain.
6. Macro state: for every session, sum each standardised factor over the last 21
   sessions (six numbers). Standardise each of the six series to mean 0 and
   standard deviation 1 across the sessions in the window that have a full
   21-session sum.
7. Pattern matching, stage one: among past sessions t that have a full macro
   state and whose following 21 sessions end on or before the decision date, pick
   the 50 whose state vector is closest to today's in Euclidean distance.
8. Pattern matching, stage two: for each of the 100 stocks, take its total return
   over the 21 sessions following each of the 50 matched sessions. Its score is
   the mean of these 50 returns divided by their standard deviation.
9. In each cluster, select the stock with the highest score, provided the score
   is above zero. Give each selected stock a weight of 10% of NAV. A cluster with
   no positive score leaves its 10% in cash. No shorting and no leverage; all
   signal instruments have weight 0. Hold until the next month-end.

Implementation notes
* Stock columns are all columns other than the seven signal tickers, in
  alphabetical order. Ties (screening, cluster merges, cluster winners) go to the
  alphabetically first stock; ties in neighbour distance go to the earlier date.
* ^TNX and ^IRX are yields, so their factors use first differences.
* Standard deviations are sample ones (ddof = 1). A factor or state series with
  zero standard deviation, and any factor value still missing after the
  forward-fill, is set to 0.
* "Including the first and the decision date" is read as: a price is required on
  both of those sessions.
* A stock with a constant return over the correlation window gets correlation 0
  with the others. A stock whose matched returns have zero standard deviation
  scores 0.
* With fewer than 100 eligible stocks all of them are used; with fewer than 10
  the portfolio is in cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNALS = ["^TNX", "^IRX", "HYG", "IEF", "TIP", "USO", "UUP"]
MIN_ROWS = 400
MIN_COVERAGE = 0.98
SCREEN_SIZE = 100
CORR_WINDOW = 252
CLUSTERS = 10
STATE_WINDOW = 21
HORIZON = 21
ANALOGUES = 50
SLICE = 0.10


def macro_factors(prices: pd.DataFrame) -> np.ndarray:
    """Six scaled factors, one row per session from the window's second session."""
    signals = prices[SIGNALS].ffill()
    returns = signals[["HYG", "IEF", "TIP", "USO", "UUP"]].pct_change()
    factors = pd.DataFrame(
        {
            "level": signals["^TNX"].diff(),
            "slope": (signals["^TNX"] - signals["^IRX"]).diff(),
            "credit": returns["HYG"] - returns["IEF"],
            "inflation": returns["TIP"] - returns["IEF"],
            "oil": returns["USO"],
            "dollar": returns["UUP"],
        }
    ).iloc[1:]
    std = factors.std()
    return (factors / std.where(std > 0.0)).fillna(0.0).to_numpy(dtype=float)


def asymmetry_scores(factors: np.ndarray, returns: np.ndarray) -> np.ndarray:
    """Mean over factors of |upside beta - downside beta| for every stock."""
    total = np.zeros(returns.shape[1])
    for k in range(factors.shape[1]):
        f = factors[:, k]
        design = np.column_stack([np.ones(len(f)), np.maximum(f, 0.0), np.minimum(f, 0.0)])
        coef = np.linalg.lstsq(design, returns, rcond=None)[0]
        total += np.abs(coef[1] - coef[2])
    return total / factors.shape[1]


def average_linkage(returns: np.ndarray, n_clusters: int) -> list[list[int]]:
    """Cluster the columns of ``returns``; members are column positions."""
    centred = returns - returns.mean(axis=0)
    norm = np.sqrt((centred ** 2).sum(axis=0))
    unit = centred / np.where(norm > 0.0, norm, 1.0)
    corr = unit.T @ unit
    corr = np.clip((corr + corr.T) / 2.0, -1.0, 1.0)
    dist = np.sqrt(0.5 * (1.0 - corr))
    np.fill_diagonal(dist, np.inf)

    members = {i: [i] for i in range(returns.shape[1])}
    while len(members) > n_clusters:
        # The first minimum in row-major order has i < j.
        i, j = divmod(int(np.argmin(dist)), dist.shape[0])
        size_i, size_j = len(members[i]), len(members[j])
        merged = (size_i * dist[i] + size_j * dist[j]) / (size_i + size_j)
        merged[i] = np.inf
        merged[j] = np.inf
        dist[i, :] = merged
        dist[:, i] = merged
        dist[j, :] = np.inf
        dist[:, j] = np.inf
        members[i] = members[i] + members.pop(j)
    return [sorted(members[i]) for i in sorted(members)]


def matched_sessions(factors: np.ndarray) -> np.ndarray:
    """Price-window row numbers of the past sessions most like today."""
    state = pd.DataFrame(factors).rolling(STATE_WINDOW).sum()
    full = state.dropna()
    std = full.std()
    scaled = ((state - full.mean()) / std.where(std > 0.0)).to_numpy(dtype=float)
    # A new array: the one returned by to_numpy can be read-only.
    z = np.where((std > 0.0).to_numpy(), scaled, 0.0)

    # Factor row r is price row r + 1; its following HORIZON sessions must have ended.
    candidates = np.arange(STATE_WINDOW - 1, len(factors) - HORIZON)
    distance = np.sqrt(((z[candidates] - z[-1]) ** 2).sum(axis=1))
    nearest = np.argsort(distance, kind="stable")[:ANALOGUES]
    return candidates[nearest] + 1


class Strategy(BaseStrategy):
    universe = ["SP500", "^TNX", "^IRX", "HYG", "IEF", "TIP", "USO", "UUP"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_ROWS:
            return {}

        stocks = sorted(t for t in prices.columns if t not in SIGNALS)
        present = prices[stocks].notna()
        eligible_mask = (
            (present.mean() >= MIN_COVERAGE) & present.iloc[0] & present.iloc[-1]
        )
        eligible = [t for t in stocks if eligible_mask[t]]
        if len(eligible) < CLUSTERS:
            return {}

        levels = prices[eligible].ffill().to_numpy(dtype=float)
        returns = levels[1:] / levels[:-1] - 1.0
        returns = np.where(np.isfinite(returns), returns, 0.0)
        factors = macro_factors(prices)

        # Screening: keep the most asymmetric stocks, back in alphabetical order.
        asymmetry = asymmetry_scores(factors, returns)
        keep = np.sort(np.argsort(-asymmetry, kind="stable")[:SCREEN_SIZE])

        clusters = average_linkage(returns[-CORR_WINDOW:, keep], CLUSTERS)

        matched = matched_sessions(factors)
        forward = levels[matched + HORIZON][:, keep] / levels[matched][:, keep] - 1.0
        mean = forward.mean(axis=0)
        std = forward.std(axis=0, ddof=1)
        score = np.divide(mean, std, out=np.zeros_like(mean), where=std > 0.0)

        target: dict[str, float] = {}
        for cluster in clusters:
            best = cluster[int(np.argmax(score[cluster]))]
            if score[best] > 0.0:
                target[eligible[int(keep[best])]] = SLICE
        return target
