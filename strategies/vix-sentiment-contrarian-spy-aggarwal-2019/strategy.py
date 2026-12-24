"""Contrarian fear-gauge sentiment timing on the S&P 500.

Paper: Aggarwal, D. (2019), "Defining and measuring market sentiments: a review
of the literature", Qualitative Research in Financial Markets.
doi:10.1108/qrfm-03-2018-0033

The paper is a literature review with no trading rule. The rule below is the
library's own assumption (see meta.replication.deviations).

Rules (meta.json "rules"):
1. Signal: on each trading day compute the VIX close's percentile rank within
   its own previous 500 sessions (including today; the engine gives at most
   about 700).
2. Entry: if no position is held and the VIX percentile rank is at or above
   0.90, go long SPY with weight 1.0 (executes at the next close).
3. Exit: while long, exit to cash (weight 0) when the VIX percentile rank falls
   below 0.50, or after 20 sessions since entry, whichever comes first.
4. Otherwise return no change. Never short. Cash earns nothing. The strategy is
   expected to be in cash most of the time (roughly 80-90%).
5. ^VIX weight is always 0.

Implementation notes
* Percentile rank = fraction of the window's VIX closes (today included) that
  are <= today's close.
* If fewer than 500 valid VIX closes are available, the available ones are used
  as long as there are at least 250; with fewer, no change is made.
* The current position is read from ctx.holdings. The holding period is
  ctx.sessions_held("SPY", prices), counted from the session the entry
  executed; the exit signal fires once it reaches 20 and executes at the next
  close (the engine's one-session execution lag).
* All signals are checked on daily closes only.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
MIN_WINDOW = 250
ENTRY_RANK = 0.90
EXIT_RANK = 0.50
MAX_HOLD = 20
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        vix = prices["^VIX"].iloc[-WINDOW:].dropna()
        if len(vix) < MIN_WINDOW:
            return None
        today = float(vix.iloc[-1])
        rank = float((vix <= today).mean())

        held = ctx.holdings.get("SPY", 0.0) != 0.0
        if not held:
            if rank >= ENTRY_RANK:
                return {"SPY": WEIGHT, "^VIX": 0.0}
            return None

        if rank < EXIT_RANK or ctx.sessions_held("SPY", prices) >= MAX_HOLD:
            return {"SPY": 0.0, "^VIX": 0.0}
        return None
