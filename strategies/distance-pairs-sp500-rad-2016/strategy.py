"""Distance-method pairs trading on S&P 500 stocks.

Paper: Rad, H., Low, R. K. Y. and Faff, R. (2016), "The profitability of pairs
trading strategies: distance, cointegration and copula methods", Quantitative
Finance. doi:10.1080/14697688.2016.1164337

Rules (meta.json "rules"):
1. Universe: S&P 500 members on the decision date. Decide daily.
2. Semi-annual cycles: the trading period T0 is the first session of the most
   recent January or July. The formation window is the 252 sessions ending the
   session before T0. On each day, recompute the whole cycle by replaying
   history from T0 to today.
3. Formation: use only stocks with complete prices through the formation window
   and from T0 to today. Rescale each stock's price to 1 on the first day of the
   formation window. For every stock pair, compute the sum of squared
   differences between the two normalised price series over the formation
   window. Select the 20 pairs with the smallest sum. A stock may appear in at
   most one pair (go down the ranking and skip pairs that reuse a stock). For
   each selected pair, the formation standard deviation (sigma) is the standard
   deviation of the normalised-price difference over the formation window.
4. Trading period: for each pair, the spread is the normalised price of stock A
   minus that of stock B. The normalisation uses the formation-window start
   prices. Replay the days from T0 on. A flat pair opens when
   |spread| > 2*sigma: long the lower-priced leg and short the higher-priced
   leg. A closing signal occurs when the spread crosses zero, or on the last
   session before the next T0. A pair that is closed can reopen on a later
   divergence.
5. Weights: each open pair holds +0.05 in the long leg and -0.05 in the short
   leg, as fractions of NAV. Closed or unopened pairs hold 0. The maximum gross
   exposure is 2.0 and the rest is cash. A pair whose stock leaves the index
   mid-period is closed.
6. At the start of each new cycle all positions are reset and new pairs are
   formed.

Implementation notes
* The engine keeps no state, so every call rebuilds the cycle: T0 is the first
  session in the window of January (decision month Jan-Jun) or July (Jul-Dec)
  of the decision date's year. If fewer than 252 sessions precede T0 in the
  window, the strategy holds nothing.
* Eligible stocks are today's columns with no missing (or non-positive) price
  from the formation start to today. Because the eligible set is re-derived
  each day from today's members, a stock that leaves the index drops out and
  its pair closes (rule 5); the greedy pair selection is simply rerun on the
  remaining stocks (simplest reading of rule 3 "from T0 to today").
* SSD uses the identity |a-b|^2 = |a|^2 + |b|^2 - 2 a.b over all pairs.
  Ties are broken deterministically by (ticker-sorted) column order.
* sigma uses the sample standard deviation (ddof=1).
* "Crosses zero" = the spread reaches or passes zero on the opposite side of
  its opening sign. A pair closed on a day can reopen from the next day on.
  Signals are checked on daily closes only.
* The "last session before the next T0" is the last session of June or
  December: on that day every position is closed.
* To avoid trading on drift every day, the strategy returns None (keep) when
  the open legs and their signs equal the current holdings and current gross
  exposure is at most 2.0; otherwise (and always on T0) it sends the exact
  +/-0.05 weights, with 0 for held stocks no longer in an open pair.
* lookback = 400 sessions covers 252 formation sessions plus up to ~128
  trading sessions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 252
N_PAIRS = 20
ENTRY_SIGMA = 2.0
LEG = 0.05
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        date = ctx.date
        # Last session before the next T0: close everything.
        if ctx.is_month_end and date.month in (6, 12):
            return self._finalize({}, prices, ctx, force=False)

        idx = prices.index
        start_month = 7 if date.month >= 7 else 1
        mask = np.asarray((idx.year == date.year) & (idx.month == start_month))
        if not mask.any():
            return self._finalize({}, prices, ctx, force=False)
        t0_pos = int(np.argmax(mask))
        if t0_pos < FORMATION:
            return self._finalize({}, prices, ctx, force=False)
        is_t0 = t0_pos == len(prices) - 1

        data = prices.iloc[t0_pos - FORMATION:]
        ok = data.notna().all() & (data > 0).all()
        cols = sorted(c for c in data.columns[ok.to_numpy()])
        if len(cols) < 2:
            return self._finalize({}, prices, ctx, force=is_t0)
        arr = data[cols].to_numpy(dtype=float)
        norm = arr / arr[0]
        form = norm[:FORMATION]
        trade = norm[FORMATION:]

        # Sum of squared differences for all pairs.
        sq = (form ** 2).sum(axis=0)
        ssd = sq[:, None] + sq[None, :] - 2.0 * (form.T @ form)
        iu, ju = np.triu_indices(len(cols), 1)
        order = np.argsort(ssd[iu, ju], kind="stable")

        pairs: list[tuple[int, int]] = []
        used: set[int] = set()
        for k in order:
            i, j = int(iu[k]), int(ju[k])
            if i in used or j in used:
                continue
            pairs.append((i, j))
            used.update((i, j))
            if len(pairs) >= N_PAIRS:
                break

        target: dict[str, float] = {}
        for i, j in pairs:
            sigma = float(np.std(form[:, i] - form[:, j], ddof=1))
            spread = trade[:, i] - trade[:, j]
            pos = 0  # +1: long A / short B; -1: short A / long B
            for s in spread:
                if pos == 0:
                    if s > ENTRY_SIGMA * sigma:
                        pos = -1
                    elif s < -ENTRY_SIGMA * sigma:
                        pos = 1
                elif pos * s >= 0.0:
                    pos = 0
            if pos != 0:
                target[cols[i]] = float(pos * LEG)
                target[cols[j]] = float(-pos * LEG)

        return self._finalize(target, prices, ctx, force=is_t0)

    @staticmethod
    def _finalize(target: dict[str, float], prices: pd.DataFrame, ctx: Context,
                  force: bool) -> dict[str, float] | None:
        held = {t: float(w) for t, w in ctx.holdings.items() if w != 0}
        gross = sum(abs(w) for w in held.values())
        same = set(held) == set(target) and all(
            np.sign(held[t]) == np.sign(target[t]) for t in target
        )
        if same and gross <= MAX_GROSS and not force:
            return None
        columns = set(prices.columns)
        out = {t: 0.0 for t in held if t in columns}
        out.update({t: w for t, w in target.items() if t in columns})
        return out
