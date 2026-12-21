"""SPY overnight reversal after a late-day move.

Paper: Trainor, W. J. (2010), "Do Leveraged ETFs Increase Volatility",
Technology and Investment 1(3), 215-220. doi:10.4236/ti.2010.13026

Rules (meta.json "rules"):
1. Instrument: SPY only, 1-minute bars, regular hours.
2. Decision times each US session: 15:30 ET (record reference price), 15:59 ET
   (signal and entry), and 09:30 ET the next session (exit).
3. At 15:30 store SPY's close of the 15:30 bar as P_1530.
4. At 15:59 compute r = (latest close at 15:59) / P_1530 - 1, the return over
   roughly the last 30 minutes.
5. If r < 0, set the SPY weight to +1.0 (long). If r > 0, set the weight to
   -1.0 (short). If r == 0, set 0. The order fills one minute later, at the
   16:00 close.
6. At the 09:30 decision on the next session, set the SPY weight to 0. It fills
   about one minute after the open, which stands in for the open price.
7. No position is held during the day; the strategy is flat from the morning
   exit until the 15:59 entry. Skip days with half-day sessions or missing bars
   (hold no position).
8. Cash earns nothing. Gross exposure never exceeds 1.

Implementation notes
* The engine's earliest allowed clock decision is 09:31 (the first 1-minute bar
  ends at 09:31), so the morning exit decides at 09:31 and fills at the minute
  ending 09:32, about two minutes after the open instead of one.
* Strategies keep no state, so "storing" P_1530 means reading it back at 15:59:
  it is the close of today's 1-minute bar ending 15:30, which is still in the
  60-bar window. The 15:30 decision itself trades nothing (returns None).
* "Latest close at 15:59" is the close of today's bar ending 15:59, the last
  bar completed at the 15:59 decision.
* Half-day sessions: the engine skips the 15:30 and 15:59 clock times on days
  that close early, so no entry is made and the position stays flat. If either
  the 15:30 or the 15:59 bar is missing (or NaN), no entry is made; any open
  position (which should not exist) is closed.
* The morning exit closes any SPY position (weekend/holiday gaps are simply held
  through until the next session's morning exit). When already flat it returns
  None so nothing is traded.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
WEIGHT = 1.0
EXIT_MINUTE = 9 * 60 + 31
ENTRY_MINUTE = 15 * 60 + 59


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    decision_times = ["09:31", "15:30", "15:59"]
    bar = "1Min"
    fields = ["close"]
    lookback = 60

    def _flat(self, ctx: Context) -> dict[str, float] | None:
        return {TICKER: 0.0} if ctx.holdings.get(TICKER, 0.0) != 0.0 else None

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        if t is None:
            return None
        hhmm = t.hour * 60 + t.minute

        # Morning exit.
        if hhmm == EXIT_MINUTE:
            return self._flat(ctx)

        # 15:30: reference price is read back at 15:59; nothing to trade.
        if hhmm != ENTRY_MINUTE:
            return None

        # 15:59: signal and entry.
        day = t.normalize()
        t1530 = day + pd.Timedelta(hours=15, minutes=30)
        t1559 = day + pd.Timedelta(hours=15, minutes=59)
        close = prices[TICKER]
        if t1530 not in close.index or t1559 not in close.index:
            return self._flat(ctx)
        p_1530 = float(close.loc[t1530])
        p_1559 = float(close.loc[t1559])
        if not (math.isfinite(p_1530) and math.isfinite(p_1559)) or p_1530 <= 0.0:
            return self._flat(ctx)

        r = p_1559 / p_1530 - 1.0
        if r < 0.0:
            return {TICKER: WEIGHT}
        if r > 0.0:
            return {TICKER: -WEIGHT}
        return {TICKER: 0.0}
