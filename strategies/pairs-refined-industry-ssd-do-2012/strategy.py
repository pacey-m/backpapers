"""Distance pairs trading within correlation-matched peer groups (cost-aware).

Paper: Do, B. and Faff, R. W. (2012), "Are Pairs Trading Profits Robust to
Trading Costs?", The Journal of Financial Research.
doi:10.1111/j.1475-6803.2012.01317.x

Rules (meta.json "rules"):
1. Decisions are made every session (D). Pairs are re-formed every 126 sessions;
   between re-formations only entries and exits are processed.
2. Formation: on a re-formation date, take the closes of current S&P 500 members
   over the last 252 sessions, dropping any stock with missing data. Normalize
   each stock to 1.0 at the start of the window (cumulative-return index).
3. For every stock pair, compute the sum of squared differences (SSD) of the
   normalized price series. Select the 20 pairs with the lowest SSD, taking pairs
   in ascending SSD order and skipping any pair that reuses a stock already
   selected.
4. For each selected pair, compute the standard deviation (sd) of the spread
   (normalized A minus normalized B) over the formation window.
5. Trading: each day, recompute the spread using normalized prices (rebased with
   the formation-window start prices). If no position is open and the spread is
   above +2 sd, short A and long B. If it is below -2 sd, long A and short B.
   A position is closed when the spread crosses zero. It is also closed at the
   next re-formation, or when either stock leaves the S&P 500 or lacks data.
6. Do not open a new position in a pair on the same day it was closed.
7. Sizing: each open pair gets a gross weight of 1/20 of NAV, +1/40 on the long
   stock and -1/40 on the short stock. Unused slots stay in cash, so total gross
   exposure is at most 1.
8. The strategy is dollar-neutral when pairs are open and is flat otherwise. If
   no position is open it returns zero weights.

Implementation notes
* The contract forbids state between calls, so the pair state is rebuilt on
  every call from the price window: the current formation is found, pairs are
  re-selected, and each pair's open/closed status is replayed day by day from
  the formation date to t. This replaces the extraction step's suggestion to
  keep state on ``self``.
* Re-formation schedule: without a stored session counter, "every 126 sessions"
  is anchored to the calendar as the first session of January and of July
  (about 124-128 sessions apart). The formation window is the 252 sessions
  ending at (and including) that date; trading starts on the formation date.
* Only today's index members are in ``prices``, so formation uses today's
  members that have complete data over the formation window. If membership
  changes during a trading period, the replayed pair selection can change too
  (unavoidable without state). Stocks are sorted by ticker; A is the
  alphabetically first stock of a pair; SSD ties break by ticker order.
* Pairs with zero formation sd are skipped. A pair with a missing price on any
  day of the trading period is closed and stays closed until re-formation.
  "Crosses zero" is read as the spread reaching or passing zero.
* Stocks already held on the correct side are kept (None) rather than
  rebalanced to exactly 1/40, so open pairs drift without daily trading; held
  stocks not in an open pair are closed. If nothing changes, None is returned.
  Signals use daily closes only.
* lookback = 400 sessions: 252 formation sessions plus up to ~130 sessions of
  trading period.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORM_WINDOW = 252
N_PAIRS = 20
ENTRY_SD = 2.0
LEG_WEIGHT = 1.0 / 40.0
REFORM_MONTHS = (1, 7)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 400

    @staticmethod
    def _formation_row(index: pd.DatetimeIndex) -> int | None:
        months = index.month.to_numpy()
        n = len(months)
        new_month = np.zeros(n, dtype=bool)
        new_month[1:] = months[1:] != months[:-1]
        ok = new_month & np.isin(months, REFORM_MONTHS) & (np.arange(n) >= FORM_WINDOW - 1)
        cand = np.flatnonzero(ok)
        return int(cand[-1]) if len(cand) else None

    @staticmethod
    def _select_pairs(form: pd.DataFrame) -> list[tuple[str, str, float]]:
        form = form[sorted(form.columns)]
        first = form.iloc[0]
        valid = form.notna().all() & (first > 0)
        form = form.loc[:, valid]
        if form.shape[1] < 2:
            return []
        tickers = list(form.columns)
        x = form.to_numpy(dtype=float) / form.iloc[0].to_numpy(dtype=float)
        sq = (x ** 2).sum(axis=0)
        ssd = sq[:, None] + sq[None, :] - 2.0 * (x.T @ x)
        ii, jj = np.triu_indices(len(tickers), 1)
        vals = ssd[ii, jj]
        order = np.lexsort((jj, ii, vals))
        used: set[int] = set()
        pairs: list[tuple[str, str, float]] = []
        for k in order:
            i, j = int(ii[k]), int(jj[k])
            if i in used or j in used:
                continue
            spread = x[:, i] - x[:, j]
            sd = float(np.std(spread, ddof=1))
            used.add(i)
            used.add(j)
            if sd > 0.0 and np.isfinite(sd):
                pairs.append((tickers[i], tickers[j], sd))
            if len(used) >= 2 * N_PAIRS or len(pairs) >= N_PAIRS:
                break
        return pairs[:N_PAIRS]

    @staticmethod
    def _replay(a_px: np.ndarray, b_px: np.ndarray, a0: float, b0: float, sd: float) -> int:
        """Position in A at the last day: +1 long A, -1 short A, 0 flat."""
        pos = 0
        for pa, pb in zip(a_px, b_px):
            if not (np.isfinite(pa) and np.isfinite(pb)):
                return 0  # lacks data: closed for the rest of the period
            s = pa / a0 - pb / b0
            closed_today = False
            if pos == -1 and s <= 0.0:
                pos, closed_today = 0, True
            elif pos == 1 and s >= 0.0:
                pos, closed_today = 0, True
            if pos == 0 and not closed_today:
                if s > ENTRY_SD * sd:
                    pos = -1
                elif s < -ENTRY_SD * sd:
                    pos = 1
        return pos

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        i_f = self._formation_row(prices.index)
        if i_f is None:
            return {}
        form = prices.iloc[i_f - FORM_WINDOW + 1 : i_f + 1]
        pairs = self._select_pairs(form)
        start = form.iloc[0]
        trade = prices.iloc[i_f:]

        desired: dict[str, float] = {}
        for a, b, sd in pairs:
            pos = self._replay(
                trade[a].to_numpy(dtype=float), trade[b].to_numpy(dtype=float),
                float(start[a]), float(start[b]), sd,
            )
            if pos != 0:
                desired[a] = pos * LEG_WEIGHT
                desired[b] = -pos * LEG_WEIGHT

        if not desired:
            return {}

        out: dict[str, float | None] = {}
        for t, w in desired.items():
            held = float(ctx.holdings.get(t, 0.0))
            out[t] = None if held * w > 0.0 else float(w)
        columns = set(prices.columns)
        for t, h in ctx.holdings.items():
            if t not in desired and t in columns and h != 0.0:
                out[t] = 0.0

        if all(v is None for v in out.values()):
            return None
        return out
