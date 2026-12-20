"""Intraday lag-two sign reversal on SPY (30-minute bars).

Paper: Noguer Alonso, M. (2026), "Zero-Day Options on a Strike Grid: Gamma
Concentration and Return Variance", Zenodo. doi:10.5281/zenodo.25248964
(The paper is a statistical study; this trading rule is derived from its
lag-two sign-agreement finding.)

Rules (meta.json "rules"):
1. Use 30-minute SPY bars during regular hours (09:30-16:00 ET). Decision times
   each session are 10:30, 11:00, 11:30, 12:00, 12:30, 13:00, 13:30, 14:00,
   14:30, 15:00 and 15:30.
2. At decision time t_k, compute the 30-minute bar return
   r_k = close(t_k)/close(t_{k-1}) - 1 and the previous bar's return r_{k-1}.
   The first bar of the day runs from the 09:30 open to 10:00. Both returns
   must come from the same session.
3. Signal: target weight = -1.0 * sign(r_{k-1}), so the position is the
   opposite of the sign of the return two bars earlier. If r_{k-1} equals 0,
   the target is 0. The position is held over the following 30-minute bar.
4. At the 15:30 decision time, set the target weight to 0 so the book is flat
   before the close and nothing is carried overnight. Cash earns nothing.
5. Gross weight is at most 1.0. The weight is 1.0 long or short, never higher.

Implementation notes
* bar = "30Min", fields = ["open", "close"]. Bars are indexed by their end time
  and the engine's bars are anchored at the 09:30 open. Only today's bars are
  used, so no return spans the overnight gap. The first bar's return is
  close(10:00) / open(09:30) - 1 (rule 2); later bars are close-to-close.
* At a decision, the latest completed bar is bar k (ending at t_k) and the one
  before it is bar k-1; the target is -sign(r_{k-1}). r_k itself does not enter
  the signal. If fewer than two same-day bars exist, the target is 0 (flat).
* Decisions run at 10:30 ... 15:00 (signal) and 15:30 (flat). One extra
  decision, "close-1", only ever flattens: on normal days the book is already
  flat after 15:30 so it does nothing, but on early-close days (when the later
  clock times are skipped) it enforces rule 4's "nothing carried overnight".
* Orders fill one minute after the decision (engine rule). When the target has
  the same direction as the position already held (or both are flat), the
  strategy returns None so the position is kept untraded instead of being
  re-sent every half hour (the held weight drifts slightly with price within
  that bar).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SIGNAL_TIMES = {
    "10:30", "11:00", "11:30", "12:00", "12:30", "13:00",
    "13:30", "14:00", "14:30", "15:00",
}
POSITION_SIZE = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    decision_times = [
        "10:30", "11:00", "11:30", "12:00", "12:30", "13:00",
        "13:30", "14:00", "14:30", "15:00", "15:30", "close-1",
    ]
    bar = "30Min"
    fields = ["open", "close"]
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = float(ctx.holdings.get(TICKER, 0.0))
        target = self._target(prices, ctx)

        held_sign = 0.0 if held == 0.0 else (1.0 if held > 0.0 else -1.0)
        target_sign = 0.0 if target == 0.0 else (1.0 if target > 0.0 else -1.0)
        if held_sign == target_sign:
            return None
        return {TICKER: target}

    def _target(self, prices: pd.DataFrame, ctx: Context) -> float:
        if ctx.time is None:
            return 0.0
        hhmm = f"{ctx.time.hour:02d}:{ctx.time.minute:02d}"
        if hhmm not in SIGNAL_TIMES:
            return 0.0  # 15:30 (rule 4) or the early-close safety flatten

        opens = prices["open"][TICKER]
        closes = prices["close"][TICKER]
        today = closes.index.normalize() == ctx.time.normalize()
        o = opens[today]
        c = closes[today]
        if len(c) < 2:
            return 0.0

        base = c.shift(1)
        base = base.where(base.notna(), o)  # first bar: from the 09:30 open
        rets = c / base - 1.0
        r_prev = float(rets.iloc[-2])
        if not pd.notna(r_prev) or r_prev == 0.0:
            return 0.0
        return -POSITION_SIZE if r_prev > 0.0 else POSITION_SIZE
