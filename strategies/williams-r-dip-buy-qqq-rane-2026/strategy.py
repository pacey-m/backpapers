"""Williams %R(10) oversold dip buy on QQQ.

Paper: Rane, S. (2026), "Legends Versus the Index: A Preregistered Backtest of
Famous Traders' Published Rules", Zenodo. doi:10.5281/zenodo.24966072

Rules (meta.json "rules"):
1. Decide at each daily close (rebalance D). Compute Williams %R(10) from QQQ
   adjusted closes only: HH = highest close of the last 10 sessions including
   today, LL = lowest close of the last 10 sessions including today,
   %R = -100 * (HH - close) / (HH - LL). If HH == LL, treat %R as -50.
2. If flat and %R < -90, set the target weight to +1.0 (100% long QQQ). The
   engine fills at the next session's close.
3. If long, hold (return no change) until %R > -30 at a daily close, then set
   weight 0. Also exit if the position has been held 20 sessions (safety time
   stop).
4. No short positions, no 200-day filter, no leverage. Idle cash earns nothing.
5. Expected to be invested roughly 10-20% of days, so out of the market most of
   the time.

Implementation notes
* The current position is read from ctx.holdings (long if the QQQ weight > 0).
* The time stop uses ctx.sessions_held: sessions after the entry session (the
  session the buy filled). The position is closed once that count reaches 20.
  The 20-session stop is checked on daily closes, like every signal.
* On days when neither an entry nor an exit fires, the strategy returns None,
  so the position is not rebalanced and drifts with its price.
* lookback = 30 sessions: 10 rows are enough for %R, and the window must be
  longer than 20 rows so sessions_held can reach the time stop.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
WR_WINDOW = 10
ENTRY_LEVEL = -90.0
EXIT_LEVEL = -30.0
MAX_HOLD_SESSIONS = 20
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices[TICKER].iloc[-WR_WINDOW:]
        if len(window) < WR_WINDOW or window.isna().any():
            return None
        close = float(window.iloc[-1])
        hh = float(window.max())
        ll = float(window.min())
        if hh == ll:
            wr = -50.0
        else:
            wr = -100.0 * (hh - close) / (hh - ll)
        if not math.isfinite(wr):
            return None

        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if is_long:
            held = ctx.sessions_held(TICKER, prices)
            if wr > EXIT_LEVEL or held >= MAX_HOLD_SESSIONS:
                return {TICKER: 0.0}
            return None

        if wr < ENTRY_LEVEL:
            return {TICKER: LONG_WEIGHT}
        return None
