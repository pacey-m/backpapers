"""Market intraday momentum on SPY: the first half-hour predicts the last half-hour.

Paper: Radev, V. (2026), "What Survives at a Retail Broker? Four Published
Trading Anomalies Re-tested on CFD Data with Spread, Commission and Overnight
Financing", SSRN. doi:10.2139/ssrn.7772040
(Standard parameters follow Gao, Han, Li and Zhou 2018.)

Rules (meta.json "rules"):
1. Use 1-minute regular-hours bars of SPY. The strategy decides at three times
   each session: 10:00, 15:30 and close-1 (15:59 ET).
2. Signal: r_first = close of the 10:00 ET bar divided by the previous session's
   last regular-hours close (16:00 ET), minus 1. This return includes the
   overnight gap.
3. At the 15:30 decision (fills at 15:31): if r_first > 0, set the SPY weight to
   +1.0 (100% of NAV long). If r_first < 0, set it to -1.0 (100% of NAV short).
   If r_first is exactly 0 or cannot be computed, set it to 0.
4. At the close-1 decision (15:59, fills at the 16:00 close): set the SPY weight
   to 0 so that no position is held overnight.
5. At the 10:00 decision: no trade. Only record or compute the signal.
6. Outside the 15:31 to 16:00 window, all capital is in cash, which earns nothing.

Implementation notes
* Bars are indexed by their END time, so "the 10:00 bar" is the minute bar
  ending at 10:00 (09:59-10:00) of the decision's session, and the previous
  close is the last bar of the latest earlier session in the window.
* The signal is recomputed at the 15:30 decision from the bars in the window
  (no state is kept between calls); the 10:00 decision returns None (no trade).
* lookback = 800 one-minute bars: today's bars up to 15:30 (360) plus a full
  previous session (390), with margin.
* Early-close days: the engine skips the 15:30 clock time when the session
  closes earlier, so no position is opened that day; close-1 still fires
  (12:59) and returns flat.
* If the 10:00 bar or the previous close is missing, the 15:30 weight is 0.
* Any decision that is neither 10:00 nor 15:30 (close-1, or the engine's forced
  first decision) returns {} (flat); when already flat this trades nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SIGNAL_HOUR, SIGNAL_MINUTE = 10, 0
ENTRY_HOUR, ENTRY_MINUTE = 15, 30
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    decision_times = ["10:00", "15:30", "close-1"]
    bar = "1Min"
    fields = ["close"]
    lookback = 800

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        if t is None:
            return {}
        if t.hour == SIGNAL_HOUR and t.minute == SIGNAL_MINUTE:
            return None  # rule 5: no trade at 10:00
        if not (t.hour == ENTRY_HOUR and t.minute == ENTRY_MINUTE):
            return {}  # rule 4: flat at close-1

        # Rule 3: 15:30 decision.
        close = prices[TICKER]
        idx = close.index
        days = idx.normalize()
        today = t.normalize()

        today_mask = days == today
        signal_mask = today_mask & (idx.hour == SIGNAL_HOUR) & (idx.minute == SIGNAL_MINUTE)
        prev = close[days < today].dropna()
        if not signal_mask.any() or prev.empty:
            return {TICKER: 0.0}

        p_signal = float(close[signal_mask].iloc[-1])
        p_prev = float(prev.iloc[-1])
        if not (p_prev > 0.0) or p_signal != p_signal:
            return {TICKER: 0.0}

        r_first = p_signal / p_prev - 1.0
        if r_first > 0.0:
            return {TICKER: POSITION}
        if r_first < 0.0:
            return {TICKER: -POSITION}
        return {TICKER: 0.0}
