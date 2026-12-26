"""Entropy-informed risk parity on equity indices.

Paper: Carbone, A., Ponta, L., Riso, L. and Zoia, M. G. (2026), "Entropy-informed
risk parity and structural risk allocation", International Review of Financial
Analysis. doi:10.1016/j.irfa.2026.105551

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, DIA, EWG, EWI. Decide at the last session of each month
   using only data up to and including that date.
2. For each ETF compute daily log returns of adjusted closes. The volatility
   series is the sample standard deviation (ddof=1) of the last 5 daily returns,
   computed for every session. Keep the most recent 500 values of that series, or
   all available if fewer. If fewer than 252 values are available, hold cash.
3. For each moving-average window n in {5, 10, 15, 20, 25, 30, 35, 40, 45, 50},
   compute the trailing n-session simple average of the volatility series and,
   where the average is defined, the sign of (volatility minus average). A zero
   difference takes the previous sign.
4. A cluster is a run of sessions between two consecutive sign changes, and its
   duration tau is the number of sessions in the run. Discard the incomplete
   first and last runs.
5. For each n, P(tau) is the relative frequency of cluster durations. The
   reference Q(tau) is proportional to tau^(-1.5) (the random-walk case, Hurst
   exponent 0.5) for integer tau from 1 to L, normalised to sum to one, where L
   is the number of volatility values used.
6. For each n compute the Kullback-Leibler divergence
   D(n) = sum over observed tau of P(tau) * ln(P(tau) / Q(tau)). The ETF's
   divergence D is the average of D(n) over the windows that have at least one
   complete cluster.
7. Risk-averse risk budgets: b_i = (1 / max(D_i, 1e-6)) divided by the sum of
   that quantity over the five ETFs.
8. Estimate the sample covariance matrix of the daily log returns of the five
   ETFs over the most recent 500 sessions (or all available, matching the
   volatility sample).
9. Find the long-only risk-budgeting weights: minimise
   0.5 * x'Cx - sum_i b_i * ln(x_i) with x > 0 (for example by cyclical
   coordinate descent until the change is below 1e-10), then set
   w_i = x_i / sum(x), so that each ETF's share of portfolio variance equals b_i.
10. Hold these weights, fully invested with no leverage or short positions, until
    the next month-end. The portfolio is never out of the equity market.

Implementation notes
* lookback = 505 sessions: 505 prices give 504 returns and 500 volatility values.
* Sessions with a missing price in any of the five ETFs are dropped before
  returns are computed.
* The moving averages are taken over the kept (at most 500) volatility values.
* Zero differences at the start of a sign series (no previous sign) are dropped.
* The covariance uses the same return dates as the volatility values.
* Coordinate descent stops when the largest absolute change in x over a full
  sweep is below 1e-10 (with a fixed cap on the number of sweeps).
* Degenerate cases the rules do not cover (an ETF with no complete cluster in any
  window, or with zero return variance) are held in cash.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 5
MAX_VOL_VALUES = 500
MIN_VOL_VALUES = 252
MA_WINDOWS = (5, 10, 15, 20, 25, 30, 35, 40, 45, 50)
REFERENCE_EXPONENT = 1.5
MIN_DIVERGENCE = 1e-6
TOLERANCE = 1e-10
MAX_SWEEPS = 10_000


def cluster_durations(vol: pd.Series, window: int) -> np.ndarray:
    """Lengths of the complete runs of the sign of (vol - its moving average)."""
    diff = (vol - vol.rolling(window).mean()).dropna()
    sign = pd.Series(np.sign(diff.to_numpy()))
    sign = sign.where(sign != 0.0).ffill().dropna().to_numpy()
    starts = np.flatnonzero(sign[1:] != sign[:-1]) + 1
    # Differences between consecutive run starts exclude the first and last runs.
    return np.diff(starts)


def divergence(vol: pd.Series) -> float | None:
    """Average Kullback-Leibler divergence of cluster durations from Q."""
    length = len(vol)
    norm = float((np.arange(1, length + 1, dtype=float) ** -REFERENCE_EXPONENT).sum())
    values: list[float] = []
    for window in MA_WINDOWS:
        durations = cluster_durations(vol, window)
        if durations.size == 0:
            continue
        tau, counts = np.unique(durations, return_counts=True)
        p = counts / counts.sum()
        q = tau.astype(float) ** -REFERENCE_EXPONENT / norm
        values.append(float((p * np.log(p / q)).sum()))
    if not values:
        return None
    return sum(values) / len(values)


def risk_budget_weights(cov: np.ndarray, budgets: np.ndarray) -> np.ndarray:
    """Long-only risk-budgeting weights by cyclical coordinate descent."""
    x = 1.0 / np.sqrt(np.diag(cov))
    for _ in range(MAX_SWEEPS):
        previous = x.copy()
        for i in range(len(x)):
            variance = float(cov[i, i])
            cross = float(cov[i] @ x) - variance * float(x[i])
            root = math.sqrt(cross ** 2 + 4.0 * variance * float(budgets[i]))
            x[i] = (-cross + root) / (2.0 * variance)
        if float(np.max(np.abs(x - previous))) < TOLERANCE:
            break
    return x / x.sum()


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "DIA", "EWG", "EWI"]
    rebalance = "M"
    lookback = 505

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}
        clean = prices[self.universe].dropna()
        returns = np.log(clean).diff().iloc[1:]
        vol = returns.rolling(VOL_WINDOW).std(ddof=1).dropna().iloc[-MAX_VOL_VALUES:]
        length = len(vol)
        if length < MIN_VOL_VALUES:
            return cash

        inverse: list[float] = []
        for ticker in self.universe:
            d = divergence(vol[ticker])
            if d is None:
                return cash
            inverse.append(1.0 / max(d, MIN_DIVERGENCE))
        budgets = np.array(inverse) / sum(inverse)

        cov = returns.iloc[-length:].cov().to_numpy()
        if not bool(np.all(np.diag(cov) > 0.0)):
            return cash

        w = risk_budget_weights(cov, budgets)
        return {t: float(w[i]) for i, t in enumerate(self.universe)}
