"""Inverse pairs trading in commodity futures (48-month formation, 15-month trading).

Paper: Zhang, H. and Urquhart, A. (2020), "Do momentum and reversal strategies work in
commodity futures? A comprehensive study", Review of Behavioral Finance 12(4), 375-409.
doi:10.1108/rbf-05-2019-0067

Rules (meta.json "rules"):
1. Markets: the 23 listed commodity futures, front contract, using daily settlement prices
   on NYSE sessions. Only price ratios are used, so each series acts as an excess-return
   index that includes rolls. Every position is a long-short pair.
2. Formation: at the last session of each month m, take the daily prices from the last
   session of month m-48 through the last session of month m. Divide each market's series by
   its first value in that window. Use only markets with price history over the whole window.
3. Pair selection: for every market, find the partner with the smallest sum of squared daily
   differences between the two normalised series over the formation window. Remove duplicate
   pairs, rank by that sum and keep the 5 smallest. A market may appear in more than one
   pair. For each kept pair, sigma is the standard deviation of the daily difference of the
   two normalised series over the formation window.
4. Trading period: from the first session after the formation month-end to the last session
   of month m+15. Both legs are re-normalised to 1 at the formation month-end close, and the
   spread d is the difference of these two re-normalised prices on each session.
5. Entry: checked at every session's close of the trading period except the last. A closed
   pair opens when |d| > 2 sigma. A pair can open, close and reopen any number of times.
6. Direction (inverse of the usual pairs trade): long the leg with the higher re-normalised
   price, short the leg with the lower one.
7. Exit: close an open pair at the first close where d reaches zero or changes sign relative
   to its sign at entry, and close every remaining position at the last session of month
   m+15. No stop-loss or profit target. After a convergence exit the entry test applies again.
8. Leg sizes: each leg starts at 1 unit of capital and then follows its own price without
   rebalancing: price today / price at the entry signal.
9. Committed capital: every cohort commits one fifth of its capital to each of its 5 pairs;
   capital of pairs that are not open stays in cash. A pair's contribution is
   +long-leg value / 5 in the long market and -short-leg value / 5 in the short market.
10. Overlapping cohorts: a new cohort is formed every month-end and trades for 15 months, so
    15 cohorts are live at once. Each cohort's positions are multiplied by 1/15, then netted
    by market.
11. Orders and limits: signals use each session's close and fill at the next close. Targets
    are reset only on sessions where the set of open cohort-pair positions changes. If the
    sum of absolute weights exceeds 2, all weights are scaled down proportionally to 2.

Implementation notes
* Stateless: every call rebuilds the cohorts formed 1 to 15 months before the decision
  date's month and replays each pair's open/closed state day by day. The cohort formed on
  the decision date itself (a month-end) has no positions yet. The 15-month-old cohort is
  flat on the last session of the month.
* If the formation window of any of those 15 cohorts is not yet available, hold cash.
* Gaps of up to 5 sessions are forward-filled; a market with a longer gap (or no price yet)
  inside a formation window is left out of that cohort. In a trading period the last known
  price is carried. Non-positive prices count as missing.
* sigma is the sample standard deviation (ddof=1); the spread is not demeaned.
* At each close a pair is tested either for exit (if open) or for entry (if closed), so a
  pair that converges can reopen from the next close.
* "No change" compares the open (cohort, pair, direction, entry session) set with that of
  the previous session. Targets are also sent if nothing is held but the target is not empty.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 48
TRADING_MONTHS = 15
PAIRS = 5
ENTRY_SIGMAS = 2.0
MAX_FILL = 5
MAX_GROSS = 2.0


def _select_pairs(window: np.ndarray) -> list[tuple[int, int, float]]:
    """The closest pairs of the formation window (rows x markets) as (column, column, sigma)."""
    columns = np.flatnonzero(~np.isnan(window).any(axis=0))
    if len(columns) < 2:
        return []
    norm = window[:, columns] / window[0, columns]
    distance = ((norm[:, :, None] - norm[:, None, :]) ** 2).sum(axis=0)
    np.fill_diagonal(distance, np.inf)
    partner = distance.argmin(axis=1)
    candidates = {(min(i, int(j)), max(i, int(j))) for i, j in enumerate(partner)}
    closest = sorted(candidates, key=lambda p: (distance[p], p))[:PAIRS]
    return [(int(columns[i]), int(columns[j]), float(np.std(norm[:, i] - norm[:, j], ddof=1)))
            for i, j in closest]


def _replay(spread: list[float], first: int, band: float) -> tuple[tuple[int, int], tuple[int, int]]:
    """(direction, entry row) at the previous and at the last session of ``spread``.

    ``first`` is the row of the first spread value. Direction 0 means closed, +1 long the
    first market and short the second, -1 the reverse.
    """
    state = (0, -1)
    previous = state
    for row, value in enumerate(spread, start=first):
        previous = state
        direction = state[0]
        if direction == 0:
            if abs(value) > band:
                state = (1 if value > 0.0 else -1, row)
        elif value * direction <= 0.0:
            state = (0, -1)
    return previous, state


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "HO=F", "RB=F", "NG=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZM=F", "ZL=F", "ZW=F", "KE=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "D"
    lookback = 1350

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        table = prices[self.universe]
        table = table.where(table > 0.0)
        formation = table.ffill(limit=MAX_FILL).to_numpy(dtype=float)
        traded = table.ffill().to_numpy(dtype=float)
        rows = len(table)

        months = table.index.year.to_numpy() * 12 + table.index.month.to_numpy()
        # The last row of each month in the window (for the current month: the decision date).
        month_end = {int(month): row for row, month in enumerate(months)}
        current = int(months[-1])
        oldest = current - TRADING_MONTHS - FORMATION_MONTHS
        if oldest not in month_end:
            return {}

        open_before: set[tuple[int, int, int, int, int]] = set()
        open_now: set[tuple[int, int, int, int, int]] = set()
        target = np.zeros(len(self.universe))
        for age in range(1, TRADING_MONTHS + 1):
            month = current - age
            start = month_end[month - FORMATION_MONTHS]
            formed = month_end[month]
            closes_today = age == TRADING_MONTHS and ctx.is_month_end
            for a, b, sigma in _select_pairs(formation[start:formed + 1]):
                spread = (traded[formed + 1:, a] / traded[formed, a]
                          - traded[formed + 1:, b] / traded[formed, b])
                previous, state = _replay(spread.tolist(), formed + 1, ENTRY_SIGMAS * sigma)
                if previous[0] != 0:
                    open_before.add((month, a, b, previous[0], previous[1]))
                direction, entry = state
                if direction == 0 or closes_today:
                    continue
                open_now.add((month, a, b, direction, entry))
                long, short = (a, b) if direction > 0 else (b, a)
                share = 1.0 / PAIRS / TRADING_MONTHS
                target[long] += share * traded[rows - 1, long] / traded[entry, long]
                target[short] -= share * traded[rows - 1, short] / traded[entry, short]

        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * ((MAX_GROSS - 1e-9) / gross)
        weights = {ticker: float(w) for ticker, w in zip(self.universe, target) if abs(w) > 1e-12}

        if open_now != open_before or (weights and not ctx.holdings):
            return weights
        return None
