"""Turn-of-the-month effect in four Eurozone country ETFs.

Paper: Rossi, M. and Gunardi, A. (2018), "Efficient Market Hypothesis And
Stock Market Anomalies: Empirical Evidence In Four European Countries",
Journal of Applied Business Research 34(1). doi:10.19030/jabr.v34i1.10111

Rules (meta.json "rules"):
1. Decide each session (daily rebalance). Orders fill at the next session's close.
2. Use NYSE sessions, grouped by calendar month. Let n_from_end be the position
   of the decision date counted back from the month's last session (last
   session = 1, second to last = 2), and n_from_start the position counted from
   the month's first session (first session = 1).
3. If n_from_end == 2, or n_from_end == 1, or n_from_start <= 2, hold equal
   weights of 25% in each of EWQ, EWG, EWI and EWP. Otherwise all weights are
   0 (cash).
4. Because of the next-close fill, the effective holding period runs from the
   close of the last session of the month to the close of the third session of
   the new month.
5. Weights are never negative and total gross exposure is 100% in the window.
   Cash earns nothing. The strategy is expected to be out of the market roughly
   65-70% of the time.

Implementation notes
* n_from_end = ctx.sessions_left_in_month + 1 and n_from_start =
  ctx.session_of_month, both from the published NYSE calendar (no look-ahead).
* The basket is bought at 25% each when the window starts and sold when it
  ends. On window days when the basket is already held, and on out-of-window
  days when nothing is held, the strategy returns None ("no change"), so the
  positions are not re-balanced back to exactly 25% each day; they drift for
  the few sessions of the window. This gives the expected two trades a month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["EWQ", "EWG", "EWI", "EWP"]
WEIGHT = 0.25
MAX_FROM_END = 2
MAX_FROM_START = 2


class Strategy(BaseStrategy):
    universe = ["EWQ", "EWG", "EWI", "EWP"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        n_from_end = ctx.sessions_left_in_month + 1
        n_from_start = ctx.session_of_month
        in_window = n_from_end <= MAX_FROM_END or n_from_start <= MAX_FROM_START

        held = [t for t in TICKERS if ctx.holdings.get(t, 0.0) != 0.0]
        if in_window:
            if len(held) == len(TICKERS):
                return None
            return {t: WEIGHT for t in TICKERS}
        if not held:
            return None
        return {t: 0.0 for t in TICKERS}
