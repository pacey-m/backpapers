"""Overnight drift on an India ETF (INDA).

Paper: Yadav, D. (2026), "Overnight Drift and Intraday Reversal in Indian
Equities: Post-2020 Persistence, Volatility Regimes, and Global Spillover
(2007-2026)", SSRN. doi:10.2139/ssrn.7808202

Rules (meta.json "rules"):
1. Instrument: INDA only, long or flat, weight 1.0 or 0.
2. Decision time 'close-1' (one minute before the 16:00 ET close) each US
   session: target weight +1.0 in INDA. The order fills at the close.
3. Decision time 09:30 ET each session: target weight 0 (flat). The order
   fills one minute later.
4. No stops and no volatility filter. Capital not invested stays in cash and
   earns nothing.
5. The strategy is out of the market during all regular-hours trading after
   the morning flatten, so roughly 85-90% of each session's hours.

Implementation notes
* The engine accepts intraday decision times from 09:31 onward only (a
  decision must come after the open), so the morning flatten decides at
  "09:31" instead of "09:30" and fills at 09:32 rather than 09:31. This is
  the earliest flatten the engine allows: a one-minute deviation from rule 3.
* decision_times = ["09:31", "close-1"]. "close-1" also covers early-close
  days (it fires one minute before the early close and fills at the close).
* The decision is identified by ctx.time: a morning time (before noon) means
  flatten; the close-1 decision means go long 1.0.
* The signal needs no price data, so bar = "1Min" and lookback = 1.
* If the portfolio is already in the target state (already flat in the
  morning, or already long at close-1), the strategy returns None so it does
  not re-send the same target and pay a needless rebalancing cost.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
LONG_WEIGHT = 1.0
MORNING_CUTOFF_HOUR = 12


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "I"
    lookback = 1
    decision_times = ["09:31", "close-1"]
    bar = "1Min"
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        is_morning = ctx.time is not None and ctx.time.hour < MORNING_CUTOFF_HOUR
        if is_morning:
            return {TICKER: 0.0} if held else None
        return None if held else {TICKER: LONG_WEIGHT}
