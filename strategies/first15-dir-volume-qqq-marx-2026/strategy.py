"""Nasdaq-100 first-15-minutes direction with a volume day filter (QQQ).

Paper: Marx, L. J. (2026), "The Opening Gap and Intraday Breakouts in Nasdaq-100
Futures: Day Selection, Replication and Data Quality", SSRN.
doi:10.2139/ssrn.7740185

Rules (meta.json "rules"):
1. Instrument: QQQ, using 1-minute regular-hours bars (09:30-16:00 US Eastern).
2. Decision 1 at 09:45 on each session. Opening-window return = close of the
   09:44 bar divided by the open of the 09:30 bar, minus 1.
3. Opening-window volume = sum of the volumes of the 1-minute bars from 09:30 to
   09:44 on the current day.
4. Volume filter: compute the average opening-window volume (same 09:30-09:44
   window) over the previous 20 sessions, excluding today. The day qualifies
   only if today's opening-window volume is strictly greater than that
   20-session average.
5. If the day qualifies and the opening-window return is positive, target a QQQ
   weight of +1.0 (100% of NAV long). If it qualifies and the return is
   negative, target -1.0 (100% short). If the day does not qualify or the
   return is exactly zero, target 0 (flat).
6. The order fills one minute later (at 09:46). No stop-loss and no profit target.
7. Decision 2 at close-1 (15:59): target weight 0, so the position is closed at
   the 16:00 close. No position is held overnight.
8. Capital not in the position stays in uninvested cash, which earns nothing.

Implementation notes
* The opening window 09:30-09:44 (fifteen 1-minute bars, the bar stamped 09:44
  ending at 09:45) is exactly the first 15-minute bar of the session, which the
  engine indexes by its end time 09:45. Its open is the 09:30 bar's open, its
  close the 09:44 bar's close and its volume the sum of the fifteen 1-minute
  volumes. The strategy therefore reads 15-minute bars: this is the same
  aggregation of the 1-minute bars the rules describe, and it lets 20 prior
  sessions fit in a lookback of 600 bars (1-minute bars would need ~8,200).
  If some 1-minute bars in the window are missing, the aggregated bar uses the
  open of the first available minute and sums the minutes that exist, as the
  extraction notes ask. A session is counted in the 20-session average when it
  has an opening bar ending at 09:45 (a missing minute inside the window cannot
  be detected from the aggregate; this is the simplest reading).
* With fewer than 20 prior opening windows in the window, or no opening bar
  today, the strategy stays flat.
* At close-1 the target is 0 every day (whether or not a position is open); on
  early-close days close-1 is one minute before that day's close.
* The 09:45 decision runs before any trade of the day, so the position is flat
  then and the decision simply sets the day's target.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
AVG_SESSIONS = 20
WEIGHT = 1.0
WINDOW_END_HOUR = 9
WINDOW_END_MINUTE = 45


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = ["09:45", "close-1"]
    bar = "15Min"
    fields = ["open", "close", "volume"]
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        now = ctx.time
        is_entry = (
            now is not None
            and now.hour == WINDOW_END_HOUR
            and now.minute == WINDOW_END_MINUTE
        )
        if not is_entry:
            return {TICKER: 0.0}  # close-1: flat into the close

        idx = prices.index
        is_open_bar = (idx.hour == WINDOW_END_HOUR) & (idx.minute == WINDOW_END_MINUTE)
        opening = prices.loc[is_open_bar]
        if len(opening) == 0:
            return {TICKER: 0.0}
        last_ts = opening.index[-1]
        if last_ts.normalize() != now.normalize():
            return {TICKER: 0.0}  # no opening window today

        prior = opening.iloc[:-1]
        if len(prior) < AVG_SESSIONS:
            return {TICKER: 0.0}

        prior_vol = prior["volume"][TICKER].iloc[-AVG_SESSIONS:].astype(float)
        avg_vol = float(prior_vol.mean())
        today_vol = float(opening["volume"][TICKER].iloc[-1])
        w_open = float(opening["open"][TICKER].iloc[-1])
        w_close = float(opening["close"][TICKER].iloc[-1])

        values = (avg_vol, today_vol, w_open, w_close)
        if any(not math.isfinite(v) for v in values) or w_open <= 0.0:
            return {TICKER: 0.0}
        if not today_vol > avg_vol:
            return {TICKER: 0.0}

        ret = w_close / w_open - 1.0
        if ret > 0.0:
            return {TICKER: WEIGHT}
        if ret < 0.0:
            return {TICKER: -WEIGHT}
        return {TICKER: 0.0}
