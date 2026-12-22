"""Simple distance pairs trading on S&P 500 members.

Paper: Do, B. and Faff, R. W. (2010), "Does Simple Pairs Trading Still Work?",
Financial Analysts Journal 66(4), 83-95. doi:10.2469/faj.v66.n4.1

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Run daily (D) but form
   pairs only twice a year.
2. Trading periods run January to June and July to December. On the first
   session of each period, form pairs using the previous 252 sessions of
   adjusted closes. Use only stocks with a full 252-session history and no
   missing prices.
3. Normalize each stock's price to 1.0 at the start of the formation window
   (cumulative return index). For every stock pair, compute the sum of squared
   differences between the two normalized series. Select the 20 pairs with the
   smallest sum, using each stock in at most one pair (skip a pair if either
   stock was already chosen). For each selected pair, store the standard
   deviation of the normalized-price spread over the formation window.
4. During the trading period, restart the normalized prices at 1.0 at the first
   session of the period, so the spread is measured in the same units as in
   formation. Each day, for each pair, compute the spread = normalized A minus
   normalized B.
5. Entry: if a pair is flat and the absolute spread is above 2 times its
   formation standard deviation, open the pair. Short the higher-priced leg
   (the stock that rose relative to the other) and go long the other. Each leg
   has weight 1/40 of NAV (so each pair is 1/20 gross and dollar-neutral). The
   maximum gross exposure is 1.0.
6. Exit: close the pair when the spread crosses zero (changes sign or hits
   zero), or on the last session of the period. Do not open new positions on
   the last 5 sessions of the period. After a close, the pair may re-open only
   if the 2-standard-deviation condition triggers again.
7. A stock that leaves the index or lacks a price is dropped and its pair is
   closed. Capital not in pairs stays in cash. Signals use closes and trades
   fill at the next close, per the engine.

Implementation notes
* Stateless: on every call the period start (first session of the current
  half-year in the window) is found from the calendar, the pairs are re-formed
  from the 252 sessions strictly before it, and each pair's position is
  re-simulated day by day from the period start up to t.
* The engine only passes today's index members, so formation uses the stocks
  that are members on the decision date (and have a clean 252-session
  formation history). A stock that left the index since the period start is
  therefore missing and its pair is closed; an index change can in rare cases
  reshuffle the greedy pair selection mid-period (simplest stateless reading).
* A pair whose leg has any missing price since the period start is treated as
  dropped (flat for the rest of the period).
* Pair legs are ordered alphabetically (A = first ticker); ties in the sum of
  squared differences are broken by ticker order (stable sort).
* Formation spread standard deviation uses ddof=1. A pair with a zero or
  non-finite standard deviation is not traded.
* On a day the spread crosses zero the pair closes and stays flat that day; it
  can re-open from the next session on.
* "Last 5 sessions" are counted with the published NYSE calendar
  (ctx.sessions_left_in_month in June/December). On the period's last session
  every pair is closed (the order fills at the next close).
* Positions are only traded when their state changes: an open leg already held
  with the right sign is kept (None), so it drifts with its price; if nothing
  changes the method returns None.
* lookback = 400 sessions covers 252 formation sessions plus a full trading
  period (at most ~128 sessions).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 252
N_PAIRS = 20
ENTRY_K = 2.0
LEG = 1.0 / 40.0
BLACKOUT = 5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 400

    def _desired(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        idx = prices.index
        t = idx[-1]
        t_half = t.month > 6
        if t.month in (6, 12) and ctx.is_month_end:
            return {}  # last session of the period: close everything

        in_period = (np.asarray(idx.year) == t.year) & ((np.asarray(idx.month) > 6) == t_half)
        pos0 = int(np.flatnonzero(in_period)[0])
        if pos0 < FORMATION:
            return {}

        form = prices.iloc[pos0 - FORMATION:pos0]
        trade = prices.iloc[pos0:]
        first = form.iloc[0]
        valid = form.notna().all() & (first > 0)
        cols = sorted(valid.index[valid.to_numpy()])
        n = len(cols)
        if n < 2:
            return {}

        x = form[cols].to_numpy(dtype=float) / first[cols].to_numpy(dtype=float)
        sq = (x ** 2).sum(axis=0)
        ssd = sq[:, None] + sq[None, :] - 2.0 * (x.T @ x)
        iu, ju = np.triu_indices(n, k=1)
        order = np.argsort(ssd[iu, ju], kind="stable")

        used: set[int] = set()
        pairs: list[tuple[int, int]] = []
        for o in order:
            i, j = int(iu[o]), int(ju[o])
            if i in used or j in used:
                continue
            pairs.append((i, j))
            used.update((i, j))
            if len(pairs) == N_PAIRS:
                break

        # Entry blackout: last BLACKOUT sessions of the period (June / December).
        length = len(trade)
        blackout = np.zeros(length, dtype=bool)
        if t.month in (6, 12):
            months = np.asarray(trade.index.month)
            for k in range(length):
                if months[k] == t.month:
                    after = (length - 1 - k) + ctx.sessions_left_in_month
                    blackout[k] = after <= BLACKOUT - 1

        desired: dict[str, float] = {}
        for i, j in pairs:
            sigma = float(np.std(x[:, i] - x[:, j], ddof=1))
            if not (np.isfinite(sigma) and sigma > 0.0):
                continue
            a, b = cols[i], cols[j]
            pa = trade[a].to_numpy(dtype=float)
            pb = trade[b].to_numpy(dtype=float)
            if np.isnan(pa).any() or np.isnan(pb).any() or pa[0] <= 0 or pb[0] <= 0:
                continue  # dropped leg: pair closed
            spread = pa / pa[0] - pb / pb[0]
            state = 0
            for k in range(length):
                s = spread[k]
                if state != 0:
                    if s * state <= 0:
                        state = 0
                elif not blackout[k] and abs(s) > ENTRY_K * sigma:
                    state = 1 if s > 0 else -1
            if state != 0:
                desired[a] = -LEG * state  # spread > 0: A is the leader, short it
                desired[b] = LEG * state
        return desired

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        desired = self._desired(prices, ctx)
        out: dict[str, float | None] = {}
        for tk, w in desired.items():
            held = float(ctx.holdings.get(tk, 0.0))
            out[tk] = None if held * w > 0 else float(w)
        for tk in ctx.holdings:
            if tk not in desired and tk in prices.columns:
                out[tk] = 0.0
        if all(v is None for v in out.values()):
            return None
        return out
