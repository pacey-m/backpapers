"""Internal Bar Strength (IBS) mean reversion on QQQ.

Paper: Lo Presti, F. (2026), "Mean Reversion Meets Trend: A Two-Strategy
Portfolio with Crisis Protection", SSRN working paper. doi:10.2139/ssrn.7816561

Rules (meta.json "rules"):
1. Decision time: once per session at 'close-1' (15:59 ET), using one daily bar
   (open, high, low, close) built from the 1-minute data up to that minute. The
   order fills one minute later, at the close.
2. Compute IBS = (C - L) / (H - L), where C is the last price at the decision
   time and H and L are the session's high and low so far. If H == L, treat the
   signal as absent.
3. Entry: if flat and IBS < 0.20, target weight +1.0 in QQQ.
4. Exit: while long, if the current close C is above the previous session's
   close, set the target weight to 0 (the first up close). Otherwise keep the
   position (no change).
5. A position entered on a day does not exit on that same day. Exit checks start
   with the next session.
6. Never short and use no leverage. Weight is either 0 or 1.0. Cash earns nothing.
7. No stop-loss and no maximum holding period. The paper's stated exit is the
   first up close only.

Implementation notes
* bar = "1Min" with fields high/low/close. At "close-1" the last completed bar
  is the one ending at 15:59 (12:59 on early-close days), so today's bars cover
  the session from the open up to the decision minute. H and L are the max/min
  of those bars' highs/lows; C is the last bar's close.
* "Previous session's close" is the close of the last bar of the previous
  session in the window (the bar ending at that session's 16:00 or early close).
  lookback = 600 one-minute bars always contains all of today's bars plus the
  end of the previous session. If no previous-session bar is available, the
  exit signal is treated as absent (keep the position).
* Rule 5: with one decision per session and a fill one minute after it, an entry
  can never be exited on the same day; as a guard, a position whose entry lies
  within today's bars is kept unchanged.
* Rules 3 and 4 are exclusive: while long only the exit rule is checked, while
  flat only the entry rule. Days on which nothing fires return None.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
IBS_THRESHOLD = 0.20
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["high", "low", "close"]
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if len(prices) == 0:
            return None
        days = prices.index.normalize()
        today = days[-1]
        is_today = days == today

        high = prices["high"][TICKER][is_today].dropna()
        low = prices["low"][TICKER][is_today].dropna()
        close_today = prices["close"][TICKER][is_today].dropna()
        if len(close_today) == 0 or len(high) == 0 or len(low) == 0:
            return None
        c = float(close_today.iloc[-1])

        held = ctx.holdings.get(TICKER, 0.0) > 0.0

        if held:
            # Rule 5: never exit a position entered within today's session.
            if ctx.sessions_held(TICKER, prices) < int(is_today.sum()):
                return None
            prev_close = prices["close"][TICKER][~is_today].dropna()
            if len(prev_close) == 0:
                return None
            if c > float(prev_close.iloc[-1]):
                return {TICKER: 0.0}
            return None

        h = float(high.max())
        l = float(low.min())
        if not h > l:
            return None
        ibs = (c - l) / (h - l)
        if ibs < IBS_THRESHOLD:
            return {TICKER: WEIGHT}
        return None
