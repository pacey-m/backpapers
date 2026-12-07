"""Correlation-selected pairs trading on S&P 500 stocks.

Paper: Kim, M. (2026), "Behavioral Economics in the Stock Market: The Deviation
From Expected Utility Theory", SSRN. doi:10.2139/ssrn.7728861

Rules (meta.json "rules"):
1. Formation date: the last session of each calendar month. The pairs chosen on
   that date are traded on every session of the following calendar month, up to
   and including the next formation date, where positions are re-derived from
   the new pairs.
2. Formation universe: the stocks that are S&P 500 members on the formation
   date and have a valid adjusted close on every one of the last 253 sessions up
   to and including the formation date (252 daily returns).
3. Pair selection: compute daily log returns over those 252 sessions and the
   Pearson correlation matrix of all universe stocks. Sort all distinct pairs by
   correlation, highest first. Greedily take pairs in that order, skipping any
   pair that shares a stock with a pair already taken, until 20 pairs are chosen.
4. Spread: for pair (A, B), with A the ticker that sorts first alphabetically,
   the spread is s_t = ln(P_A,t) - ln(P_B,t). On the formation date, compute its
   mean m and standard deviation sd (population, ddof=0) over the same 253
   formation sessions. These values stay fixed for the whole trading month. The
   z-score is z_t = (s_t - m) / sd.
5. Signal path: for each pair, replay the sessions from the first session after
   the formation date up to and including the current decision date, starting
   flat. While flat: if z > +2, open SHORT-SPREAD (short A, long B); if z < -2,
   open LONG-SPREAD (long A, short B). While SHORT-SPREAD: close when z <= 0, or
   when z > +4 (stop-loss). While LONG-SPREAD: close when z >= 0, or when
   z < -4 (stop-loss). After a stop-loss, the pair cannot be re-opened for the
   rest of the trading month. After a normal close at the mean, it can be
   re-opened by a new +-2 signal.
6. Forced close: if either leg is no longer an S&P 500 member, or has no valid
   close on the current date, the pair is closed and cannot be re-opened for the
   rest of the month.
7. Weights: each open pair gets +0.05 of NAV on its long leg and -0.05 on its
   short leg. The sum over all open pairs is the target weight of each stock (a
   stock appears in at most one pair). Gross exposure is at most 2.0, net zero.
   Capital not used by open pairs stays in cash, which earns nothing.
8. Positions in pairs that are not selected again at a new formation date are
   closed. Pairs that are selected again restart flat in the replay and re-open
   only on a fresh +-2 signal in the new month.
9. The target weights are returned every session. Trades fill at the next
   session's close.

Implementation notes
* Stateless: on every call the formation date is located in the window, the
  pairs are recomputed and the z-path is replayed from the session after the
  formation date to today.
* Formation date: if today is a month-end (ctx.is_month_end), today is the
  formation date; the replay window is then empty, so every pair is flat and
  the portfolio is flat on that session (rules 1, 5 and 8 read literally).
  Otherwise it is the last session of the previous calendar month in the window.
* Membership approximation: the engine only shows today's members, so the
  formation universe is "today's columns with 253 valid positive closes up to
  the formation date". Stocks removed from the index since the formation date
  are missing (their pairs would be force-closed by rule 6 anyway) and stocks
  added since then can be selected. This can change a few pairs in months with
  index changes.
* A NaN close for either leg on any replay session force-closes the pair for
  the rest of the month (rule 6). Today's columns are all priced today.
* At most one state change per session: a pair closed on a session is not
  re-opened on the same session.
* Pairs whose formation sd is 0 or NaN are skipped during selection (they do
  not count toward the 20 and do not block their stocks). Correlation ties are
  broken by ticker order. Fewer than 20 valid pairs: trade the ones found.
* Before 253 sessions of formation history exist, the strategy holds nothing.
* lookback = 300 sessions: 253 formation sessions plus up to ~23 sessions of
  the trading month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_SESSIONS = 253
N_PAIRS = 20
ENTRY_Z = 2.0
STOP_Z = 4.0
LEG_WEIGHT = 0.05


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n = len(prices)
        if n == 0:
            return {}
        periods = prices.index.to_period("M")
        if ctx.is_month_end:
            f = n - 1
        else:
            before = np.flatnonzero(np.asarray(periods < periods[-1]))
            if len(before) == 0:
                return {}
            f = int(before[-1])
        if f + 1 < FORMATION_SESSIONS:
            return {}
        if f == n - 1:
            return {}  # formation today: empty replay, all pairs flat

        # Formation universe (rule 2), tickers sorted alphabetically.
        block = prices.iloc[f + 1 - FORMATION_SESSIONS:f + 1]
        ok = block.notna().all() & (block > 0).all()
        tickers = sorted(str(c) for c in block.columns[ok.to_numpy()])
        if len(tickers) < 2:
            return {}
        logp = np.log(block[tickers].to_numpy(dtype=float))
        rets = np.diff(logp, axis=0)
        std = rets.std(axis=0)
        keep = np.flatnonzero(std > 0)
        if len(keep) < 2:
            return {}
        tickers = [tickers[k] for k in keep]
        logp = logp[:, keep]
        rets = rets[:, keep]
        z = (rets - rets.mean(axis=0)) / rets.std(axis=0)
        corr = z.T @ z / rets.shape[0]

        # Greedy selection of non-overlapping pairs (rule 3).
        ii, jj = np.triu_indices(len(tickers), k=1)
        c = corr[ii, jj]
        fin = np.isfinite(c)
        ii, jj, c = ii[fin], jj[fin], c[fin]
        order = np.lexsort((jj, ii, -c))
        used: set[int] = set()
        pairs: list[tuple[int, int, float, float]] = []
        for k in order:
            a, b = int(ii[k]), int(jj[k])
            if a in used or b in used:
                continue
            s = logp[:, a] - logp[:, b]
            m, sd = float(s.mean()), float(s.std())
            if not np.isfinite(sd) or sd <= 0.0 or not np.isfinite(m):
                continue
            pairs.append((a, b, m, sd))
            used.update((a, b))
            if len(pairs) >= N_PAIRS:
                break

        # Replay each pair over the trading month (rules 5-6).
        post = prices.iloc[f + 1:]
        out: dict[str, float] = {}
        for a, b, m, sd in pairs:
            ta, tb = tickers[a], tickers[b]
            pa = post[ta].to_numpy(dtype=float)
            pb = post[tb].to_numpy(dtype=float)
            state, dead = 0, False
            for x, y in zip(pa, pb):
                if not (np.isfinite(x) and np.isfinite(y) and x > 0 and y > 0):
                    state, dead = 0, True
                    break
                zt = (math_log(x) - math_log(y) - m) / sd
                if state == 0:
                    if zt > ENTRY_Z:
                        state = -1
                    elif zt < -ENTRY_Z:
                        state = 1
                elif state == -1:
                    if zt > STOP_Z:
                        state, dead = 0, True
                        break
                    if zt <= 0.0:
                        state = 0
                else:
                    if zt < -STOP_Z:
                        state, dead = 0, True
                        break
                    if zt >= 0.0:
                        state = 0
            if dead or state == 0:
                continue
            out[ta] = float(state * LEG_WEIGHT)
            out[tb] = float(-state * LEG_WEIGHT)
        return out


def math_log(x: float) -> float:
    return float(np.log(x))
