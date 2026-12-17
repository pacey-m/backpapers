"""One-line intraday momentum with a late flat exit (SPY proxy).

Paper: Anirudh, K. S. (2026), "A one-line momentum rule as the benchmark for
intelligent intraday trading systems: evidence from NIFTY 50", SSRN working
paper 7727020. doi:10.2139/ssrn.7727020

Rules (meta.json "rules"):
1. Use 30-minute bars of SPY, regular hours only. Decision times are 10:30,
   11:30, 12:30, 13:30 and 14:30 US Eastern.
2. At each decision time, compute the return of the last 60 minutes: the close
   of the latest completed bar divided by the close two bars earlier, minus 1.
3. If that return is above 0, the target weight is +1.0 SPY. If it is below 0,
   the target weight is -1.0. If it is exactly 0, keep the current position.
4. At 15:30 Eastern, set the weight to 0 (late flat exit). No position is held
   overnight.
5. No stops, no leverage beyond 1x. Cash earns nothing.

Implementation notes
* Bars are indexed by their END time. A bar ending exactly at the decision time
  counts as completed, so at 14:30 the latest bar is the one ending 14:30 and
  the reference close is the bar ending 13:30 (two bars earlier).
* Rule 2 is applied literally as ``close[-1] / close[-3] - 1``. At 10:30 the
  session has only two bars (ending 10:00 and 10:30), so the reference close is
  the previous session's last bar (its 16:00 or early close): the 10:30 signal
  therefore includes the overnight gap. This is the simplest literal reading.
* Missing data counts as "no change": if the latest bar is not the one ending
  at the decision time, if fewer than three bars are available, or if a close is
  NaN or non-positive, the strategy returns ``None``.
* If the target has the same sign as the position already held, ``None`` is
  returned (the position is kept, not re-traded back to exactly 1.0), so no
  cost is paid for re-sending the same signal every hour.
* The 15:30 decision flattens regardless of any signal. On early-close days
  (13:00 close) the 13:30, 14:30 and 15:30 decisions are skipped by the engine,
  so an extra "close-1" decision flattens any remaining position to honour
  "No position is held overnight" (rule 4). On normal days the position is
  already flat by then and that decision does nothing.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SIGNAL_TIMES = ["10:30", "11:30", "12:30", "13:30", "14:30"]
EXIT_TIME = "15:30"
BARS_BACK = 2          # 60 minutes = two 30-minute bars
WEIGHT = 1.0

_SIGNAL_HM = {(int(s[:2]), int(s[3:])) for s in SIGNAL_TIMES}


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = SIGNAL_TIMES + [EXIT_TIME, "close-1"]
    bar = "30Min"
    fields = ["close"]
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = float(ctx.holdings.get(TICKER, 0.0))
        t = ctx.time
        if t is None:
            return None

        # Late flat exit (15:30, or close-1 on early-close days).
        if (t.hour, t.minute) not in _SIGNAL_HM:
            return {TICKER: 0.0} if held != 0.0 else None

        # Signal decision: the latest bar must be the one ending at the decision time.
        if len(prices) < BARS_BACK + 1:
            return None
        last_ts = prices.index[-1]
        if not (last_ts.date() == t.date() and last_ts.hour == t.hour
                and last_ts.minute == t.minute):
            return None

        close = prices[TICKER]
        now = float(close.iloc[-1])
        ref = float(close.iloc[-1 - BARS_BACK])
        if not (math.isfinite(now) and math.isfinite(ref)) or now <= 0.0 or ref <= 0.0:
            return None

        ret = now / ref - 1.0
        if ret > 0.0:
            target = WEIGHT
        elif ret < 0.0:
            target = -WEIGHT
        else:
            return None  # exactly 0: keep the current position

        if held * target > 0.0:
            return None  # already positioned in the signal's direction
        return {TICKER: target}
