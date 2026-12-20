"""Distance-method pairs trading on point-in-time S&P 500 members.

Paper: Bowen, D. A. and Hutchinson, M. C. (2014), "Pairs trading in the UK
equity market: risk and return", European Journal of Finance.
doi:10.1080/1351847x.2014.953698

Rules (meta.json "rules"):
1. Formation: on the first session of each month (and at the start), take the
   S&P 500 members on that date that have complete closes over the previous
   252 sessions. Normalise each stock's close to 1.0 at the start of the window.
2. Compute for every pair the sum of squared differences of the normalised
   price series over the 252 sessions. Select the 20 pairs with the smallest
   sum, using each stock in at most one pair (greedy by smallest distance). For
   each selected pair record the standard deviation of the normalised spread
   (stock A minus stock B) over the formation window.
3. Trading period: the following 126 sessions or until the next monthly
   re-formation, whichever comes first; at re-formation, open pairs are closed
   and new pairs chosen (simplification: no overlapping portfolios).
4. Each day compute the spread from normalised prices (normalised with the
   formation-window starting prices). If the spread exceeds +2 formation
   standard deviations, go short A and long B; if it falls below -2, go long A
   and short B. Only enter when flat in that pair.
5. Exit a pair when the spread crosses zero (normalised prices cross), or when
   the pair is closed at re-formation. After a pair has been closed on a
   convergence it may be re-opened if the 2 SD trigger occurs again.
6. Sizing: each open pair gets gross 0.1 of NAV (+0.05 long leg, -0.05 short
   leg), so at most 20 pairs give gross 2.0 at full use; unused capital stays
   in cash. Total absolute weight must not exceed 2.
7. Since the engine acts on a signal at the next close, signals are computed
   from the close on the decision date and positions are held until an exit
   signal (return no change on days without a signal).

Implementation notes
* Stateless: on every call the pairs are re-derived from the formation window
  ending on the first session of the current month (the window is the 252
  sessions ending at and including that session), and each pair's state is
  replayed day by day from the session after formation to today.
* Membership: only today's columns are visible, so the formation set is
  today's members with complete, positive closes over the formation window.
  A stock that left the index since formation drops out (its pair is closed,
  and the greedy selection is redone without it); a recent index addition with
  full history can enter. This is the closest reading the contract allows.
* On the formation session itself every open position is closed; new pairs
  trade from the next session. The 126-session cap never binds because
  re-formation happens monthly.
* Replay: at most one action per pair per day (exit, or entry when flat). A
  short-A position (spread was above +2 SD) exits when the spread is <= 0; a
  long-A position exits when the spread is >= 0. A day with a missing price
  for either leg takes no action.
* Orders: a pair is entered only on a fresh entry signal (flat yesterday, open
  today in the replay), so the forced first decision does not jump into
  trades opened earlier in the month. Pairs held in the right direction are
  kept with None (no trade, legs drift). Any held stock not belonging to an
  open pair is closed. Days with no change return None.
* Gross cap: legs drift, so if kept positions plus new legs would exceed 2.0,
  the new legs are scaled down to fit (rule 6's cap).
* Ties in distance are broken by ticker order (columns sorted, stable sort).
  Pairs with a zero formation SD never trigger.
* lookback = 280 covers the 252-session formation window plus up to 23
  sessions of the current month.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 252
N_PAIRS = 20
ENTRY_SD = 2.0
LEG = 0.05
MAX_GROSS = 2.0


def _select_pairs(norm: pd.DataFrame) -> list[tuple[str, str]]:
    """Greedy selection of up to N_PAIRS disjoint pairs by smallest SSD."""
    cols = list(norm.columns)
    n = len(cols)
    if n < 2:
        return []
    x = norm.to_numpy(dtype=float)
    sq = (x ** 2).sum(axis=0)
    dist = sq[:, None] + sq[None, :] - 2.0 * (x.T @ x)
    iu, ju = np.triu_indices(n, k=1)
    d = dist[iu, ju]
    order = np.argsort(d, kind="stable")
    used: set[int] = set()
    pairs: list[tuple[str, str]] = []
    for k in order:
        i, j = int(iu[k]), int(ju[k])
        if i in used or j in used:
            continue
        used.add(i)
        used.add(j)
        pairs.append((cols[i], cols[j]))
        if len(pairs) >= N_PAIRS:
            break
    return pairs


def _replay(spread: np.ndarray, sd: float) -> tuple[int, int]:
    """Pair state (+1 long A, -1 short A, 0 flat) yesterday and today."""
    state, prev = 0, 0
    for s in spread:
        prev = state
        if not math.isfinite(s):
            continue
        if state == -1 and s <= 0.0:
            state = 0
        elif state == 1 and s >= 0.0:
            state = 0
        elif state == 0 and sd > 0.0:
            if s > ENTRY_SD * sd:
                state = -1
            elif s < -ENTRY_SD * sd:
                state = 1
    return prev, state


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        live = set(prices.columns)
        held = {t: float(w) for t, w in ctx.holdings.items() if w != 0.0}
        f = len(prices) - ctx.session_of_month  # row of the formation session

        # Formation day (or not enough history): close everything.
        if ctx.session_of_month == 1 or f < FORMATION - 1:
            closes = {t: 0.0 for t in held if t in live}
            return closes if closes else None

        window = prices.iloc[f - FORMATION + 1 : f + 1]
        ok = (window.notna() & (window > 0)).all()
        cols = sorted(str(c) for c in ok.index[ok.to_numpy()])
        base = window[cols].iloc[0]
        norm = window[cols] / base
        trade = prices.iloc[f + 1 :]

        out: dict[str, float | None] = {}
        new: dict[str, float] = {}
        paired: set[str] = set()
        kept_gross = 0.0
        for a, b in _select_pairs(norm):
            sd = float((norm[a] - norm[b]).std())
            if not math.isfinite(sd):
                sd = 0.0
            spread = (trade[a] / base[a] - trade[b] / base[b]).to_numpy(dtype=float)
            prev, state = _replay(spread, sd)
            if state == 0:
                continue
            ha, hb = held.get(a, 0.0), held.get(b, 0.0)
            if ha * state > 0 and hb * state < 0:
                out[a] = None
                out[b] = None
                kept_gross += abs(ha) + abs(hb)
                paired.update((a, b))
            elif prev == 0:
                new[a] = state * LEG
                new[b] = -state * LEG
                paired.update((a, b))

        for t in held:
            if t not in paired and t in live:
                out[t] = 0.0

        new_gross = sum(abs(w) for w in new.values())
        if new_gross > 0.0:
            room = max(MAX_GROSS - kept_gross - 1e-9, 0.0)
            scale = min(1.0, room / new_gross)
            for t, w in new.items():
                out[t] = float(w * scale)

        if not any(v is not None for v in out.values()):
            return None
        return out
