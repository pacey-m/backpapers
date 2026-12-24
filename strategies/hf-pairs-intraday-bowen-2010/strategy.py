"""High-Frequency Distance Pairs Trading (intraday, US large caps).

Paper: Bowen, D. A., Hutchinson, M. C. and O'Sullivan, N. (2010), "High-Frequency
Equity Pairs Trading: Transaction Costs, Speed of Execution, and Patterns in
Returns", The Journal of Trading 5(3), 31-38. doi:10.3905/jot.2010.5.3.031

Rules (meta.json "rules"):
1. Pairs are formed only within the groups: banks (JPM, BAC, C, WFC), oil (XOM,
   CVX, COP, SLB), staples (KO, PEP, PG, CL), and a fourth group (HD, LOW, UPS,
   FDX). That gives 24 candidate pairs.
2. Use 30-minute bars. Decision times are 10:00, 10:30, 11:00, ..., 15:30 New
   York time, plus 'close-1' for the forced exit.
3. Formation, recomputed once per day at the 10:00 decision: take the last 20
   sessions of 30-minute closes for each stock and normalise each series to 1.0
   at the start of the window (price divided by the first price). For each
   candidate pair, compute the spread (normalised A minus normalised B), then its
   sum of squared deviations and the standard deviation of the spread. Select the
   5 pairs with the lowest sum of squared deviations.
4. At each decision time from 10:00 to 15:00, for each selected pair not
   currently held, compute the current spread, using the same normalisation with
   the window end at the current bar. If the spread is above +2 formation
   standard deviations, short A and long B. If it is below -2, long A and short B.
5. Each open pair has 0.1 gross per leg (0.1 long and 0.1 short, so a maximum of
   5 pairs and 1.0 gross). Close a pair when the spread crosses back through 0,
   or when the spread moves to 4 standard deviations (stop-loss).
6. Do not open new positions at 15:30. At 'close-1', close all positions, so
   nothing is held overnight. Do not re-open a pair after it has been stopped out
   on the same day.
7. Keep the remaining capital in cash. The strategy is expected to be flat
   overnight and in the market only intraday.

Implementation notes
* The formation window is the 20 complete sessions before today (all their
  30-minute bars), so the selection is the same at every decision of the day,
  i.e. it is fixed at 10:00 without keeping state.
* Sum of squared deviations = sum of squared spread values over the window
  (distance method); the formation std uses ddof=1.
* "Same normalisation with the window end at the current bar": a window with the
  same number of bars as the formation window, ending at the current bar; each
  price is divided by the close at that window's first bar.
* Several selected pairs can share a stock, so per-pair state cannot be read from
  the net ``ctx.holdings``. Instead the day's pair state (open pairs, direction,
  stopped-out pairs) is rebuilt deterministically by replaying today's decision
  bars (10:00 ... current), which coincide with 30-minute bar ends.
* At each replayed decision, exits are checked first for pairs held at that
  decision; entries are then checked for pairs not held at the start of that
  decision (a pair closed at a decision is not re-opened at the same decision).
  Zero cross: a short-A pair exits when spread <= 0, a long-A pair when spread
  >= 0. Stop: short-A exits when spread >= +4 sd, long-A when spread <= -4 sd.
  A pair closed on the zero cross may re-open later the same day.
* Net weights per stock are the sum of the open pairs' legs. A stock whose net
  target did not change (and whose holding matches it) is kept with None, so
  only changed legs trade; nothing changed returns None.
* 'close-1' (a :59 decision, also on early-close days) returns {} when anything
  is held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GROUPS = [
    ["JPM", "BAC", "C", "WFC"],
    ["XOM", "CVX", "COP", "SLB"],
    ["KO", "PEP", "PG", "CL"],
    ["HD", "LOW", "UPS", "FDX"],
]
PAIRS = [(g[i], g[j]) for g in GROUPS for i in range(len(g)) for j in range(i + 1, len(g))]
FORMATION_SESSIONS = 20
N_PAIRS = 5
ENTRY_SD = 2.0
STOP_SD = 4.0
LEG = 0.1
DECISION_MINUTES = set(range(10 * 60, 15 * 60 + 31, 30))  # 10:00 ... 15:30
LAST_ENTRY_MINUTE = 15 * 60  # 15:00


class Strategy(BaseStrategy):
    universe = [t for g in GROUPS for t in g]
    rebalance = "I"
    decision_times = [f"{m // 60:02d}:{m % 60:02d}" for m in sorted(DECISION_MINUTES)] + ["close-1"]
    bar = "30Min"
    fields = ["close"]
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        flat = {} if ctx.holdings else None
        if prices.empty:
            return flat
        if ctx.time is not None and ctx.time.minute not in (0, 30):
            return flat  # close-1: forced exit

        idx = prices.index
        days = idx.normalize()
        today = days[-1]
        vals = prices.reindex(columns=self.universe).ffill().to_numpy(dtype=float)
        col = {t: i for i, t in enumerate(self.universe)}

        prior_days = days[days < today].unique()
        if len(prior_days) < FORMATION_SESSIONS:
            return flat
        form_rows = np.flatnonzero(days.isin(prior_days[-FORMATION_SESSIONS:]))
        n_win = len(form_rows)
        form = vals[form_rows]

        # Formation: 5 pairs with the lowest sum of squared spread deviations.
        cand = []
        for k, (a, b) in enumerate(PAIRS):
            ia, ib = col[a], col[b]
            s = form[:, ia] / form[0, ia] - form[:, ib] / form[0, ib]
            if not np.all(np.isfinite(s)):
                continue
            sd = float(np.std(s, ddof=1))
            if not (sd > 0.0 and np.isfinite(sd)):
                continue
            cand.append((float(np.sum(s * s)), k, ia, ib, sd))
        cand.sort()
        selected = cand[:N_PAIRS]

        # Today's decision bars.
        minutes = idx.hour * 60 + idx.minute
        steps = [int(p) for p in np.flatnonzero(days == today)
                 if int(minutes[p]) in DECISION_MINUTES and int(p) - n_win + 1 >= 0]
        last = len(idx) - 1
        if not steps or steps[-1] != last:
            return None

        def spread(p: int, ia: int, ib: int) -> float:
            base = p - n_win + 1
            return float(vals[p, ia] / vals[base, ia] - vals[p, ib] / vals[base, ib])

        state: dict[int, int] = {}  # pair index -> +1 long A/short B, -1 short A/long B
        stopped: set[int] = set()
        prev_state: dict[int, int] = {}
        for p in steps:
            prev_state = dict(state)
            held_at_start = set(state)
            allow_entry = int(minutes[p]) <= LAST_ENTRY_MINUTE
            for _, k, ia, ib, sd in selected:
                s = spread(p, ia, ib)
                if not np.isfinite(s):
                    continue
                z = s / sd
                if k in state:
                    d = state[k]
                    if (d == -1 and z >= STOP_SD) or (d == 1 and z <= -STOP_SD):
                        del state[k]
                        stopped.add(k)
                    elif (d == -1 and z <= 0.0) or (d == 1 and z >= 0.0):
                        del state[k]
                elif allow_entry and k not in held_at_start and k not in stopped:
                    if z > ENTRY_SD:
                        state[k] = -1
                    elif z < -ENTRY_SD:
                        state[k] = 1

        def net(st: dict[int, int]) -> dict[str, float]:
            w = {t: 0.0 for t in self.universe}
            for k, d in st.items():
                a, b = PAIRS[k]
                w[a] += d * LEG
                w[b] -= d * LEG
            return {t: round(v, 10) for t, v in w.items()}

        new_w, old_w = net(state), net(prev_state)
        out: dict[str, float | None] = {}
        for t in self.universe:
            held = float(ctx.holdings.get(t, 0.0))
            if new_w[t] == old_w[t] and np.sign(held) == np.sign(new_w[t]):
                out[t] = None
            else:
                out[t] = float(new_w[t])
        if all(v is None for v in out.values()):
            return None
        return out
