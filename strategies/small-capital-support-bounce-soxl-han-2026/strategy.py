"""Small-Capital Stress-Less Support Bounce on SOXL.

Paper: 韩英善 (2026), "FHAT Technical Note #097: FHAT Small-Capital Stress Less
Strategy: SOXL, SOXS & CPHI - December 22, 2026", Zenodo.
doi:10.5281/zenodo.25549479

Rules (meta.json "rules"):
1. Universe: SOXL only. Decisions are made daily on closing prices; orders fill
   at the next session's close.
2. Support level: the lowest close of the previous 20 sessions, excluding the
   current session.
3. Entry, when flat: go long with weight 1.0 if today's close is at most 2%
   above the support level (close <= 1.02 * support) and today's close is
   higher than yesterday's close (a bounce confirmation).
4. Exit, when long: set weight to 0 if the close is at least 6% above the entry
   close (profit target), or at least 5% below it (stop), or the position has
   been held for 10 sessions.
5. On days with no entry or exit signal, return no change. Cash earns nothing.
   The strategy is expected to be out of the market most of the time.
6. The entry price is the close on the decision date, used as the reference
   for the target and stop.

Implementation notes
* Target and stop are close-based: they are checked only on daily closes.
* Rule 6: the engine records ctx.entry_price as the fill close (the session
  after the decision). To follow the rule, the reference is the close of the
  session just before ctx.entry_date in the price window (the entry decision
  date). If that session is not in the window, ctx.entry_price is used.
* "Held for 10 sessions" is read as ctx.sessions_held >= 10, counted from the
  session the position was opened (filled).
* An exit day never checks for a new entry, so there is no re-entry on the
  same day as an exit.
* Fewer than 21 rows of history or a missing price means no change.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SOXL"
SUPPORT_WINDOW = 20
PROXIMITY = 0.02
TARGET = 0.06
STOP = 0.05
MAX_HOLD = 10
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 60

    def _reference_price(self, closes: pd.Series, ctx: Context) -> float:
        entered = ctx.entry_date.get(TICKER)
        if entered is not None:
            before = closes[closes.index < entered]
            if len(before) > 0:
                ref = float(before.iloc[-1])
                if math.isfinite(ref) and ref > 0.0:
                    return ref
        return float(ctx.entry_price.get(TICKER, float("nan")))

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER]
        close = float(closes.iloc[-1])
        if not math.isfinite(close):
            return None

        if ctx.holdings.get(TICKER, 0.0) != 0.0:
            ref = self._reference_price(closes, ctx)
            held = ctx.sessions_held(TICKER, prices)
            if held >= MAX_HOLD:
                return {TICKER: 0.0}
            if math.isfinite(ref) and ref > 0.0:
                change = close / ref - 1.0
                if change >= TARGET or change <= -STOP:
                    return {TICKER: 0.0}
            return None

        if len(closes) < SUPPORT_WINDOW + 1:
            return None
        window = closes.iloc[-(SUPPORT_WINDOW + 1):-1]
        if window.isna().any():
            return None
        support = float(window.min())
        prev_close = float(closes.iloc[-2])
        if close <= (1.0 + PROXIMITY) * support and close > prev_close:
            return {TICKER: WEIGHT}
        return None
