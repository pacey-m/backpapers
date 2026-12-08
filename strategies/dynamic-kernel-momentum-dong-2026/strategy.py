"""Dynamic geometric-kernel momentum on S&P 500 stocks.

Paper: Dong, F. and Zhang, N. (2026), "Revisiting Momentum Through Dynamic
Kernel Learning", European Financial Management. doi:10.1111/eufm.70104

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, the S&P 500 members on that date
   that have a valid close at every one of the last 24 month-end points used below.
2. Month-end prices: take the adjusted close on the last session of each calendar
   month. The current decision date is the latest month-end. Compute simple
   monthly returns r_m from consecutive month-end closes, using the most recent
   23 monthly returns (24 month-end prices).
3. Kernel signal: for a decay parameter lambda and a formation month-end tau,
   S_i(tau, lambda) = sum over k = 1..12 of lambda^(k-1) * r_i(tau-k+1), where
   r_i(tau) is the return of the month ending at tau (k = 1 is the most recent
   month, no skip month), divided by the sum of the weights sum_k lambda^(k-1).
4. Decay estimation: grid lambda in {0.30, 0.40, ..., 0.90, 1.00}. For each of the
   11 past formation month-ends tau = t-11 .. t-1, compute S_i(tau, lambda) for
   every stock and the cross-sectional Spearman rank correlation with the next
   month's return r_i(tau+1). Average the 11 correlations and pick the lambda with
   the highest average. Ties go to the larger lambda.
5. Portfolio formation: with the chosen lambda, compute S_i(t, lambda) for every
   eligible stock from its 12 most recent monthly returns and rank on it.
6. Long the top 10%, equally weighted, total +1.0; short the bottom 10%, equally
   weighted, total -1.0 (gross 2.0, net zero).
7. Hold until the next month-end, when everything is recomputed and rebalanced.

Implementation notes
* Month-end closes are the closes on the last session of each calendar month in
  the window (not the last non-NaN value), so a stock without a close on a
  month-end session is ineligible. The decision date counts as the latest
  month-end (this matters only for the forced first decision, not a month-end).
* lookback = 500 sessions, which spans at least 24 month-end points. If fewer are
  available, as many formation months tau (up to 11) as the data allow are used.
* Eligible stocks have a valid, positive close at every month-end point used and
  finite returns. A formation month tau is skipped if fewer than 50 stocks
  qualify; if fewer than 3 formation months remain, or no 12-month signal can be
  formed at t, the strategy holds nothing.
* Spearman correlation = Pearson correlation of average ranks. A correlation that
  is undefined (constant ranks) is left out of that lambda's average; a lambda
  with no defined correlation cannot be chosen.
* Decile size = floor(N/10), at least 1 stock per side. Ties in the signal are
  broken by ticker (alphabetical order) for determinism.
* Each side's weights are scaled by (1 - 1e-12) so that floating-point rounding
  cannot push gross exposure above the engine's 2.0 cap (economically zero).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_MONTH_POINTS = 24
N_LAGS = 12
N_TAUS = 11
MIN_TAUS = 3
MIN_STOCKS_PER_TAU = 50
LAMBDA_GRID = [0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00]
DECILE = 0.10
SIDE_WEIGHT = 1.0
GROSS_GUARD = 1.0 - 1e-12


def _kernel(rets: np.ndarray, j: int, lam: float) -> np.ndarray:
    """Normalised geometric-kernel signal at return index j (rows: months)."""
    w = lam ** np.arange(N_LAGS, dtype=float)          # k = 1..12 -> lam^(k-1)
    window = rets[j - N_LAGS + 1 : j + 1][::-1]       # row 0 = month ending at j
    return (w @ window) / w.sum()


def _rank(x: np.ndarray) -> np.ndarray:
    return pd.Series(x).rank(method="average").to_numpy(dtype=float)


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    a = a - a.mean()
    b = b - b.mean()
    denom = math.sqrt(float((a * a).sum()) * float((b * b).sum()))
    if denom <= 0.0:
        return float("nan")
    return float((a * b).sum()) / denom


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Month-end closes: the row of the last session of each calendar month.
        idx = pd.Series(prices.index, index=prices.index)
        last_sessions = idx.groupby(prices.index.to_period("M")).max()
        month_end = prices.loc[last_sessions.to_numpy()].iloc[-N_MONTH_POINTS:]

        valid = (month_end.notna() & (month_end > 0.0)).all(axis=0)
        month_end = month_end.loc[:, valid]
        rets_df = (month_end / month_end.shift(1) - 1.0).iloc[1:]
        finite = np.isfinite(rets_df.to_numpy(dtype=float)).all(axis=0)
        rets_df = rets_df.loc[:, finite]
        tickers = sorted(rets_df.columns)
        rets_df = rets_df[tickers]
        rets = rets_df.to_numpy(dtype=float)       # shape (R months, N stocks)
        n_months, n_stocks = rets.shape

        last = n_months - 1                         # return index of month ending at t
        if last < N_LAGS - 1 or n_stocks < MIN_STOCKS_PER_TAU:
            return {}

        # Formation months tau: return indices j with 12 lags and a next month.
        first_tau = max(N_LAGS - 1, last - N_TAUS)
        taus = list(range(first_tau, last))
        if len(taus) < MIN_TAUS:
            return {}

        # Decay estimation.
        corrs = {lam: [] for lam in LAMBDA_GRID}
        for j in taus:
            next_rank = _rank(rets[j + 1])
            for lam in LAMBDA_GRID:
                corrs[lam].append(_pearson(_rank(_kernel(rets, j, lam)), next_rank))

        best_lam = None
        best_score = -math.inf
        for lam in LAMBDA_GRID:                     # ascending, so >= favours larger lambda
            vals = [c for c in corrs[lam] if not math.isnan(c)]
            if not vals:
                continue
            score = float(np.mean(vals))
            if score >= best_score:
                best_score = score
                best_lam = lam
        if best_lam is None:
            return {}

        # Portfolio formation.
        signal = pd.Series(_kernel(rets, last, best_lam), index=tickers)
        if not np.isfinite(signal.to_numpy()).all():
            return {}
        n_side = max(1, int(math.floor(n_stocks * DECILE)))
        if 2 * n_side > n_stocks:
            return {}

        longs = signal.sort_values(ascending=False, kind="mergesort").index[:n_side]
        shorts = signal.sort_values(ascending=True, kind="mergesort").index[:n_side]
        w = SIDE_WEIGHT / n_side * GROSS_GUARD

        out: dict[str, float] = {str(t): float(w) for t in longs}
        out.update({str(t): float(-w) for t in shorts})
        return out
