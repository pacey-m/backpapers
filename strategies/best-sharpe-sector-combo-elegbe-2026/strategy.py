"""Walk-forward best-Sharpe sector ETF combination.

Paper: Elegbe, F. (2026), "Sector Building Blocks or Redundant Slices? Return,
Risk, and Diversification in the Select Sector SPDR ETFs Relative to the
S&P 500, 2006-2026", SSRN. doi:10.2139/ssrn.7689185

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY. Candidate portfolios
   are every subset of 3, 4 or 5 of these nine ETFs: 84 + 126 + 126 = 336
   candidates.
2. Selection date: the last session of December each year. On the very first
   rebalance date of the backtest no portfolio has been selected yet, so run
   the selection there as well.
3. At each selection date, take daily simple returns of the nine ETFs over the
   trailing 504 sessions, ending on and including the selection date.
4. For each candidate, compute its daily return as the plain average of its
   members' daily returns (equal weights, rebalanced daily).
5. For each candidate, compute its Sharpe ratio as
   mean(daily return) / std(daily return, ddof=1) * sqrt(252). No risk-free
   rate is subtracted.
6. Select the candidate with the highest Sharpe ratio. Break ties by taking the
   first candidate in the enumeration order (subset size ascending, then
   tickers in the alphabetical order listed above).
7. Weights: each selected ETF gets 1/k of NAV, where k is the number of ETFs
   selected (3, 4 or 5). All other ETFs get 0. The portfolio is fully invested
   and long-only.
8. At every other month-end, keep the same selected set and rebalance it back
   to equal weights 1/k.

Implementation notes
* Strategies may keep no state between calls, so the "stored" selected set is
  read from ctx.holdings: the portfolio is long-only and every selected ETF has
  a positive weight, so the held tickers are exactly the selected set. At a
  non-December month-end those held tickers are rebalanced to 1/k each.
* "No portfolio selected yet" is detected as ctx.holdings being empty; the
  selection then runs on that date (this covers the engine's forced first
  decision, which is not a month-end).
* A selection date is a decision with ctx.is_month_end in December.
* Candidates are enumerated in itertools.combinations order over the
  alphabetical universe (itertools itself may not be imported). np.argmax
  returns the first maximum, which implements the tie-break. A candidate with
  zero or undefined volatility gets Sharpe -inf.
* Rows with any NaN are dropped before computing returns. If fewer than 504
  returns are available, all available returns are used provided there are at
  least 252; otherwise the strategy stays in cash and retries at the next
  month-end (with no holdings the selection runs again then).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
SUBSET_SIZES = (3, 4, 5)
WINDOW = 504
MIN_OBS = 252
ANNUALISE = 252


def _combinations(n: int, k: int) -> list[tuple[int, ...]]:
    """Index subsets of size k from range(n), in itertools.combinations order."""
    out: list[tuple[int, ...]] = []

    def extend(start: int, chosen: list[int]) -> None:
        if len(chosen) == k:
            out.append(tuple(chosen))
            return
        for i in range(start, n):
            extend(i + 1, chosen + [i])

    extend(0, [])
    return out


CANDIDATES: tuple[tuple[int, ...], ...] = tuple(
    c for k in SUBSET_SIZES for c in _combinations(len(TICKERS), k)
)


def _candidate_matrix() -> np.ndarray:
    mat = np.zeros((len(CANDIDATES), len(TICKERS)))
    for row, combo in enumerate(CANDIDATES):
        for i in combo:
            mat[row, i] = 1.0 / len(combo)
    return mat


CANDIDATE_WEIGHTS = _candidate_matrix()


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "M"
    lookback = 520

    def _select(self, prices: pd.DataFrame) -> list[str]:
        clean = prices[TICKERS].dropna()
        rets = clean.pct_change().iloc[1:].iloc[-WINDOW:]
        if len(rets) < MIN_OBS:
            return []
        port = rets.to_numpy(dtype=float) @ CANDIDATE_WEIGHTS.T  # T x 336
        mean = port.mean(axis=0)
        std = port.std(axis=0, ddof=1)
        sharpe = np.full(len(CANDIDATES), -np.inf)
        ok = np.isfinite(std) & (std > 0.0) & np.isfinite(mean)
        sharpe[ok] = mean[ok] / std[ok] * math.sqrt(ANNUALISE)
        if not np.isfinite(sharpe).any():
            return []
        best = CANDIDATES[int(np.argmax(sharpe))]
        return [TICKERS[i] for i in best]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        held = [t for t in TICKERS if ctx.holdings.get(t, 0.0) > 0.0]
        is_selection_date = ctx.is_month_end and ctx.date.month == 12
        if is_selection_date or not held:
            selected = self._select(prices)
        else:
            selected = held
        if not selected:
            return {t: 0.0 for t in TICKERS}
        w = 1.0 / len(selected)
        return {t: (w if t in selected else 0.0) for t in TICKERS}
