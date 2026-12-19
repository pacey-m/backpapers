"""SOXL post-rally analog continuation.

Paper: 韩英善 (2026), "FHAT Technical Note 089: SOXL Dec 17 Outlook", Zenodo.
doi:10.5281/zenodo.25312019

Rules (meta.json "rules"):
1. Each session close, compute SOXL's 10-session return: close[t]/close[t-10]-1.
2. Entry: if flat and the 10-session return is at least +19%, go long SOXL with
   weight 1.0 (the decision is made at the close and trades fill at the next
   session's close).
3. Support level: the lowest close of the last 10 sessions before the entry
   date, recorded at entry.
4. Exit: while long, go to cash (weight 0) if any of these occur: (a) the close
   is below the entry close minus 8%; (b) the close is below the 5-session
   lowest close; (c) 10 sessions have passed since entry.
5. On other days return no change. After an exit, no new entry is allowed for
   3 sessions.
6. No shorting. Cash earns nothing. Expected to be in cash most of the time,
   since rallies of this size are infrequent.

Implementation notes
* The current position, its entry close and the sessions since entry come from
  ctx.holdings, ctx.entry_price and ctx.sessions_held. The entry close is the
  close of the fill session.
* (a) is read as close < entry close * (1 - 0.08).
* (b) The 5-session lowest close covers the 5 sessions before today, excluding
  today: close[t] < min(close[t-5..t-1]).
* (c) The position exits when ctx.sessions_held >= 10.
* All exits are close-based: signals are checked on daily closes only.
* Rule 3's support level is not used by any exit condition (exit (b) uses the
  rolling 5-session low), so it has no effect on trading and is not computed.
* Cooldown: no entry decision on the 3 sessions after an exit decision session.
  The engine does not report past exits, so the last exit is found by replaying
  rules 1-5 deterministically over the price window, including the one-session
  fill lag. The replay can differ from the live path only if the window starts
  in the middle of a trade. It resynchronises at the first flat period, and the
  120-session window is far longer than a trade (at most about 11 sessions).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SOXL"
RET_WINDOW = 10
ENTRY_THRESHOLD = 0.19
STOP_LOSS = 0.08
LOW_WINDOW = 5
MAX_HOLD = 10
COOLDOWN = 3
WEIGHT = 1.0


def _entry_signal(closes: np.ndarray, i: int) -> bool:
    if i < RET_WINDOW:
        return False
    past, now = closes[i - RET_WINDOW], closes[i]
    if not (np.isfinite(past) and np.isfinite(now)) or past <= 0.0:
        return False
    return now / past - 1.0 >= ENTRY_THRESHOLD


def _exit_signal(closes: np.ndarray, i: int, held: int, entry_px: float) -> bool:
    close = closes[i]
    if held >= MAX_HOLD:
        return True
    if np.isfinite(entry_px) and close < entry_px * (1.0 - STOP_LOSS):
        return True
    if i >= LOW_WINDOW:
        prior = closes[i - LOW_WINDOW:i]
        if np.all(np.isfinite(prior)) and close < prior.min():
            return True
    return False


def _cooldown_ok(i: int, last_exit: int | None) -> bool:
    return last_exit is None or i - last_exit > COOLDOWN


def _last_exit_decision(closes: np.ndarray, end: int) -> int | None:
    """Replay the rules on decisions 0..end-1; return the last exit decision index."""
    in_pos = False
    pending: str | None = None
    entry_idx = 0
    entry_px = float("nan")
    last_exit: int | None = None
    for i in range(end):
        if pending == "enter":
            in_pos, entry_idx, entry_px = True, i, float(closes[i])
        elif pending == "exit":
            in_pos = False
        pending = None
        if in_pos:
            if _exit_signal(closes, i, i - entry_idx, entry_px):
                pending = "exit"
                last_exit = i
        elif _cooldown_ok(i, last_exit) and _entry_signal(closes, i):
            pending = "enter"
    return last_exit


class Strategy(BaseStrategy):
    universe = ["SOXL"]
    rebalance = "D"
    lookback = 120

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].to_numpy(dtype=float)
        t = len(closes) - 1
        if t < 0 or not np.isfinite(closes[t]):
            return None

        if ctx.holdings.get(TICKER, 0.0) > 0.0:
            held = ctx.sessions_held(TICKER, prices)
            entry_px = float(ctx.entry_price.get(TICKER, float("nan")))
            if _exit_signal(closes, t, held, entry_px):
                return {TICKER: 0.0}
            return None

        if _entry_signal(closes, t) and _cooldown_ok(t, _last_exit_decision(closes, t)):
            return {TICKER: WEIGHT}
        return None
