"""Intraday reversal of large overnight gaps (sector ETF proxy).

Paper: Wang, H. (2026), "Signals Are Cheap, Trading Is Not: Why Vibe Trading Is
Harder Than Vibe Coding", SSRN working paper. doi:10.2139/ssrn.7734982

Rules (meta.json "rules"):
1. Use 1-minute bars, regular hours only. The strategy makes one entry decision
   each session at 09:31 New York time (fill at 09:32) and one exit decision at
   'close-1' (fill at the close).
2. Overnight return of each ETF on day t: the open of the first 1-minute bar of
   day t (09:30) divided by the previous session's last close (16:00), minus 1.
3. Relative gap: each ETF's overnight return minus the equal-weighted average
   overnight return of the nine ETFs that day.
4. Standardise each ETF's relative gap by the standard deviation of that ETF's
   own relative gaps over the previous 60 sessions, excluding today, to get z.
5. At 09:31, set the target weight to -0.2 for each ETF with z >= +2 (short the
   large up-gap) and +0.2 for each ETF with z <= -2 (buy the large down-gap).
   All other ETFs get weight 0. The rest of the capital stays in cash, earning
   nothing.
6. At close-1, set all weights to 0 so that no position is held overnight.
7. If no ETF passes the threshold, stay flat for the day.

Implementation notes
* Bars are 1-minute with fields open and close. At 09:31 the only bar of today
  is the one ending 09:31 (covering 09:30-09:31); its open is today's open.
  No later data is used.
* Each session's open is the open of its first bar; each session's close is the
  close of its last bar (the regular-hours close, early closes included), so
  both prices of the overnight return come from the same intraday series.
* The window may start in the middle of a session. That session's open is
  never used: it is the first session in the window, so it has no previous
  close and its gap is NaN. Its last close is valid and is used for the next
  session's gap.
* lookback = 63 * 390 bars always covers at least 62 full previous sessions,
  so 60 prior relative gaps are available (more sessions on early-close days).
* The cross-sectional average needs all nine overnight returns that day
  (otherwise that day's relative gaps are missing). An ETF is traded only if it
  has all 60 prior relative gaps and a positive standard deviation (sample
  standard deviation, ddof = 1); otherwise its weight is 0. With fewer than 60
  prior sessions the strategy stays flat.
* If today's first bar is not the 09:31 bar (missing data), the strategy stays
  flat that day.
* At close-1 the strategy returns {} (all weights 0) when it holds anything,
  and None ("no change") when it is already flat, so nothing is traded.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
HISTORY = 60          # prior sessions used for the standard deviation
Z_THRESHOLD = 2.0
POSITION = 0.2
BARS_PER_DAY = 390


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "I"
    decision_times = ["09:31", "close-1"]
    bar = "1Min"
    fields = ["open", "close"]
    lookback = 63 * BARS_PER_DAY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = ctx.time
        is_entry = t is not None and t.hour == 9 and t.minute == 31
        if not is_entry:
            # close-1: flatten everything (nothing to trade if already flat)
            return {} if ctx.holdings else None

        if len(prices) == 0:
            return {}
        day = prices.index.normalize()
        last_day = day[-1]
        today_bars = prices.index[day == last_day]
        first_bar = today_bars[0]
        if first_bar.date() != t.date() or not (first_bar.hour == 9 and first_bar.minute == 31):
            return {}

        opens = prices["open"][self.universe]
        closes = prices["close"][self.universe]
        first_open = opens.groupby(day).first()
        last_close = closes.groupby(day).last()

        gap = first_open / last_close.shift(1) - 1.0
        rel = gap.sub(gap.mean(axis=1, skipna=False), axis=0)

        hist = rel.iloc[:-1].iloc[-HISTORY:]
        if len(hist) < HISTORY:
            return {}
        sd = hist.std()
        count = hist.count()
        today_rel = rel.iloc[-1]

        out: dict[str, float] = {}
        for tk in self.universe:
            s = sd[tk]
            r = today_rel[tk]
            if count[tk] < HISTORY or pd.isna(s) or s <= 0.0 or pd.isna(r):
                continue
            z = float(r) / float(s)
            if z >= Z_THRESHOLD:
                out[tk] = -POSITION
            elif z <= -Z_THRESHOLD:
                out[tk] = POSITION
        return out
