"""Median-performer sector rotation with quarterly rebalancing.

Paper: Salotra, G. and Pinsky, E. (2026), "Sector Rotation Strategies in the
TSX 60: A Comprehensive Analysis of Risk-Adjusted Returns, Machine Learning
Applications, and Out-of-Sample Validation (2000-2025)", Journal of Risk and
Financial Management 19(1), 70. doi:10.3390/jrfm19010070

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY. The strategy is called
   on the last session of every month. It is long-only and fully invested, with
   no cash except in the no-data case below.
2. Month-end closes: group the available history of adjusted closes by calendar
   month and take the close of the last session in each month. The current call
   date is the current month's month-end.
3. Selection date q: the most recent month-end at or before the current date
   that falls in March, June, September or December. If the current date is a
   quarter-end, then q is the current date.
4. Signal at q: for each ETF, compute the six-month return as its close at q
   divided by its month-end close six calendar months earlier, minus 1. For
   example, for q at end of June, the base is the end-of-December close. No
   month is skipped.
5. Ranking: sort the nine ETFs by six-month return from highest to lowest.
   Break exact ties alphabetically by ticker. Select the ETFs ranked 4th, 5th
   and 6th, which are the three middle performers.
6. If the current date equals q (a quarter-end call), return weight 1/3 for each
   of the three selected ETFs and 0 for the other six.
7. If the current date is not a quarter-end (the two intermediate month-ends of
   each quarter), keep the same three ETFs selected at q and let them drift as
   buy-and-hold. Let b be the first session after q, when the engine executed
   the quarter-end trades. For each selected ETF i, compute
   g_i = close_i(current date) / close_i(b). Set
   weight_i = g_i / (sum of g_j over the three selected ETFs). All other ETFs
   get weight 0. This means no rebalancing trades between quarter-ends.
8. If any of the nine ETFs lacks a valid close at q or at the month-end six
   months before q, return all-zero weights for that call (all capital in
   T-bills).

Implementation notes
* Month-end dates are the last index date of each (year, month) group; the
  closes on those exact dates are used, so a missing (NaN) close on the last
  session counts as "lacking a valid close" (rule 8). A non-positive base close
  is also treated as invalid.
* The current date is the last row, which by rule 2 is the current month's
  "month-end". The engine's one forced initial decision (two sessions before
  2018-01-01, in December) is therefore treated as a quarter-end call with q
  equal to that date.
* The selection at q uses only closes at q and at the base month-end, never
  data after q, and is recomputed from history on every call (no state).
* If q or the base month is not in the window, rule 8 applies (all zeros).
  lookback = 300 sessions (about 14 months) always covers q (at most two months
  back) plus the six-month base.
* Rule 7 guard (never triggered with gap-free data): if a selected ETF lacks a
  valid close at b or at the current date, the three selected ETFs get 1/3
  each. If b is the current date, the formula gives 1/3 each anyway.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

QUARTER_MONTHS = (3, 6, 9, 12)
SIGNAL_MONTHS = 6
FIRST_RANK = 4   # select ranks 4, 5 and 6 (1-based)
N_SELECT = 3


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        zero = {t: 0.0 for t in self.universe}
        current = prices.index[-1]

        # Rule 2: last session date of each calendar month in the window.
        month_end_dates = prices.index.to_series().groupby(prices.index.to_period("M")).max()

        # Rule 3: most recent quarter-end month-end at or before the current date.
        is_quarter = [p.month in QUARTER_MONTHS for p in month_end_dates.index]
        quarter_ends = month_end_dates[is_quarter]
        if quarter_ends.empty:
            return zero
        q_period = quarter_ends.index[-1]
        q_date = quarter_ends.iloc[-1]

        # Rule 4: base month-end exactly six calendar months before q.
        base_period = q_period - SIGNAL_MONTHS
        if base_period not in month_end_dates.index:
            return zero
        base_date = month_end_dates[base_period]

        close_q = prices.loc[q_date, self.universe].astype(float)
        close_base = prices.loc[base_date, self.universe].astype(float)

        # Rule 8: all nine need valid closes at q and at the base month-end.
        if not (np.isfinite(close_q.values).all() and np.isfinite(close_base.values).all()):
            return zero
        if not (close_base > 0.0).all():
            return zero

        # Rule 5: rank by six-month return, ties alphabetical; take ranks 4-6.
        ret = close_q / close_base - 1.0
        ranked = sorted(self.universe, key=lambda t: (-float(ret[t]), t))
        selected = ranked[FIRST_RANK - 1:FIRST_RANK - 1 + N_SELECT]

        equal = {t: (1.0 / N_SELECT if t in selected else 0.0) for t in self.universe}

        # Rule 6: quarter-end call.
        if q_date == current:
            return equal

        # Rule 7: buy-and-hold drift since b, the first session after q.
        after_q = prices.index[prices.index > q_date]
        if len(after_q) == 0:
            return equal
        b = after_q[0]
        close_now = prices.loc[current, selected].astype(float)
        close_b = prices.loc[b, selected].astype(float)
        if not (np.isfinite(close_now.values).all() and np.isfinite(close_b.values).all()):
            return equal
        if not ((close_b > 0.0).all() and (close_now > 0.0).all()):
            return equal

        growth = close_now / close_b
        total = float(growth.sum())
        if not np.isfinite(total) or total <= 0.0:
            return equal
        out = dict(zero)
        for t in selected:
            out[t] = float(growth[t]) / total
        return out
