"""Long-run reversal of extreme short-run winners.

Paper: Cherubini, J. (2026), "Extreme winners, not special memes? No robust
evidence of a meme-specific long-run reversal after the 2021 retail squeeze",
Review of Behavioral Finance. doi:10.1108/rbf-06-2026-0335

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on the decision date (columns of the SP500
   price frame), plus SPY. Decisions are taken at the last session of each month.
2. Month-ends: take the last session of each calendar month inside the available
   price window, up to and including the current decision date. Keep the most
   recent 24 of them, or all available if fewer, as cohort formation dates.
3. For each formation date m, compute each stock's abnormal return: its simple
   return over the 21 sessions ending at m (close at m divided by the close 21
   sessions earlier, minus 1) minus SPY's return over the same 21 sessions. Only
   stocks with valid prices on both dates and on the current decision date are
   eligible.
4. The cohort for date m is the 5 eligible stocks with the highest abnormal
   return at m.
5. The short book is the union of all cohorts (each stock counted once even if
   it appears in several cohorts). Each stock in the short book gets weight
   -1.0 / N, where N is the number of distinct stocks, so the short book totals
   -1.0 of NAV.
6. SPY gets weight +1.0 of NAV, so gross exposure is 2.0 and net exposure is
   about zero.
7. If no stock qualifies, hold nothing (all cash, earning nothing).

Implementation notes
* Month-ends are the last index date of each (year, month) group in the window;
  the current decision date is always the last row, so it counts as a month-end
  (including on the engine's forced first decision, which is not a month-end).
* A formation date needs at least 21 earlier sessions in the window (the close
  21 rows before it); dates without them are skipped. The most recent 24
  month-ends are taken first, then those without 21 prior sessions are dropped.
* lookback = 500 sessions, the maximum the index universe allows. That covers
  about 23 usable formation dates rather than a full 24; rule 2's "or all
  available if fewer" applies.
* Stocks are the columns of ``prices`` other than SPY. Ties in abnormal return
  are broken by ticker name (alphabetical) for determinism.
* If SPY has no valid price at a formation date, that cohort is skipped.
* Floating-point guard: the -1/N weight is nudged down by one ulp if needed so
  the gross exposure never exceeds 2.0 by rounding.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
N_MONTHS = 24
WINDOW = 21
COHORT_SIZE = 5
SHORT_BOOK = 1.0
HEDGE_WEIGHT = 1.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = sorted(c for c in prices.columns if c != HEDGE)
        idx = prices.index
        # Positions of the last session of each (year, month) in the window.
        period = idx.to_period("M")
        is_last = np.append(period[1:] != period[:-1], True)
        month_end_pos = np.flatnonzero(is_last)[-N_MONTHS:]

        current = prices[stocks].iloc[-1]
        short_book: set[str] = set()
        for p in month_end_pos:
            if p < WINDOW:
                continue
            spy_now = prices[HEDGE].iloc[p]
            spy_then = prices[HEDGE].iloc[p - WINDOW]
            if not (np.isfinite(spy_now) and np.isfinite(spy_then)) or spy_then <= 0:
                continue
            spy_ret = spy_now / spy_then - 1.0
            at_m = prices[stocks].iloc[p]
            before = prices[stocks].iloc[p - WINDOW]
            valid = at_m.notna() & before.notna() & current.notna() & (before > 0)
            if not valid.any():
                continue
            abnormal = at_m[valid] / before[valid] - 1.0 - spy_ret
            ranked = pd.DataFrame(
                {"ar": abnormal.to_numpy(), "ticker": abnormal.index.to_numpy()}
            ).sort_values(["ar", "ticker"], ascending=[False, True])
            short_book.update(ranked["ticker"].iloc[:COHORT_SIZE].tolist())

        n = len(short_book)
        if n == 0:
            return {}

        w = SHORT_BOOK / n
        while sum([w] * n) > SHORT_BOOK or HEDGE_WEIGHT + sum([w] * n) > MAX_GROSS:
            w = math.nextafter(w, 0.0)
        out: dict[str, float] = {t: -float(w) for t in sorted(short_book)}
        out[HEDGE] = float(HEDGE_WEIGHT)
        return out
