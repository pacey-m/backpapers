"""10:00 Range Retest on the Nasdaq-100 (QQQ).

Paper: Syed, A. R. (2026), "The 10:00 Range Retest: An Original Intraday NAS100
Strategy - Definition and Quantitative Evaluation", Zenodo.
doi:10.5281/zenodo.24435864

Rules (meta.json "rules"):
1. Instrument: QQQ, using 5-minute bars of regular-hours data (09:30-16:00 New
   York time). At most one trade per day.
2. Range: once the 10:30 decision is reached, set range high H to the highest
   high and range low L to the lowest low of the six 5-minute bars covering
   10:00-10:30. Set the range midpoint M = (H + L) / 2.
3. Decision times are every 5 minutes from 10:35 to 15:55, plus 'close-1'.
4. Break detection: at each decision time from 10:35 onwards, until a break has
   been found, check the close of the latest completed 5-minute bar. If it is
   above H, the day's direction is long. If it is below L, the day's direction
   is short. Only the first close outside the range counts. If no break occurs
   by 15:30, there is no trade that day.
5. Retest entry for a long day: at a later decision time (no earlier than the
   bar after the break bar), if the latest completed bar's low is at or below H
   and its close is still above M, buy QQQ at weight +1.0. For a short day: if
   the bar's high is at or above L and its close is still below M, sell short
   at weight -1.0. The order fills one minute later.
6. If the setup is invalidated before entry, cancel the day. On a long day this
   means a bar close at or below M; on a short day, a bar close at or above M.
7. No new entries after 15:30.
8. Stop: for a long position the stop is M, and for a short position it is also
   M. Risk R = |entry price - M|, using the entry price recorded by the engine.
9. Target: 2R from the entry price (long: entry + 2R; short: entry - 2R).
10. Exit checks: at each decision time while in a position, close the position
    (weight 0) if the latest bar's close has crossed the stop or reached the
    target.
11. Any open position is closed at 'close-1' (15:59), so nothing is held
    overnight. Otherwise stay flat. No leverage beyond 1.0 gross.

Implementation notes
* No state is kept between calls: the day's state (H, L, M, direction, break
  bar, entry signal, cancellation) is rebuilt on every call by replaying today's
  completed 5-minute bars. Whether a position is open comes from ctx.holdings.
* Bars are indexed by their END time, so the range bars are those ending
  10:05-10:30 (exactly six are required; otherwise no trade that day). The bar
  ending 10:35 is the first one checked for a break.
* "By 15:30" / "no entries after 15:30": the break bar and the entry bar must
  end at or before 15:30 (decision at 15:30 at the latest).
* The replay stops at the first entry signal of the day. An entry order is sent
  only when that signal is on the latest bar; if the signal lies on an earlier
  bar and we are flat, the day's single trade has already happened (or was
  missed), so nothing more is done.
* Stop and target are close-based (checked on the latest bar close at each
  decision): long exits if close <= M or close >= entry + 2R; short exits if
  close >= M or close <= entry - 2R. If R <= 0 (fill on the wrong side of M),
  the position is closed at the next decision.
* 'close-1' is recognised as the only decision time not on a 5-minute grid
  (15:59, or 12:59 on half days); any position is closed there and no entry is
  made there.
* A position somehow carried from an earlier day is closed at once.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
RANGE_START_MIN = 10 * 60          # 10:00
RANGE_END_MIN = 10 * 60 + 30       # 10:30
LAST_ENTRY_MIN = 15 * 60 + 30      # 15:30
RANGE_BARS = 6
TARGET_R = 2.0
WEIGHT = 1.0


def _replay(mins: np.ndarray, high: np.ndarray, low: np.ndarray,
            close: np.ndarray, h: float, l: float, m: float) -> tuple[int, int] | None:
    """Return (bar index, direction) of the day's entry signal, or None."""
    direction = 0
    for i in range(len(mins)):
        if mins[i] <= RANGE_END_MIN:
            continue
        if mins[i] > LAST_ENTRY_MIN:
            return None
        c = close[i]
        if direction == 0:
            if c > h:
                direction = 1
            elif c < l:
                direction = -1
            continue  # the break bar cannot also be the retest bar
        if direction == 1:
            if c <= m:
                return None
            if low[i] <= h and c > m:
                return i, 1
        else:
            if c >= m:
                return None
            if high[i] >= l and c < m:
                return i, -1
    return None


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = [f"{x // 60:02d}:{x % 60:02d}" for x in range(635, 956, 5)] + ["close-1"]
    bar = "5Min"
    fields = ["high", "low", "close"]
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        t = ctx.time
        if t is None:
            return None
        pos = float(ctx.holdings.get(TICKER, 0.0))
        is_close1 = ctx.is_close or (t.hour * 60 + t.minute) % 5 != 0

        today = prices.loc[prices.index.normalize() == t.normalize()]
        mins = np.asarray(today.index.hour * 60 + today.index.minute)
        high = today["high"][TICKER].to_numpy(dtype=float)
        low = today["low"][TICKER].to_numpy(dtype=float)
        close = today["close"][TICKER].to_numpy(dtype=float)

        in_range = (mins > RANGE_START_MIN) & (mins <= RANGE_END_MIN)
        rng = None
        if int(in_range.sum()) == RANGE_BARS:
            h = float(np.max(high[in_range]))
            l = float(np.min(low[in_range]))
            if np.isfinite(h) and np.isfinite(l):
                rng = (h, l, (h + l) / 2.0)

        if pos != 0.0:
            entered = ctx.entry_date.get(TICKER)
            entry = ctx.entry_price.get(TICKER)
            if (is_close1 or rng is None or len(close) == 0 or entry is None
                    or entered is None or pd.Timestamp(entered).normalize() != t.normalize()):
                return {TICKER: 0.0}
            m = rng[2]
            c = close[-1]
            if not np.isfinite(c):
                return None
            if pos > 0:
                r = entry - m
                if r <= 0 or c <= m or c >= entry + TARGET_R * r:
                    return {TICKER: 0.0}
            else:
                r = m - entry
                if r <= 0 or c >= m or c <= entry - TARGET_R * r:
                    return {TICKER: 0.0}
            return None

        if is_close1 or rng is None or len(close) == 0:
            return None
        signal = _replay(mins, high, low, close, *rng)
        if signal is not None and signal[0] == len(close) - 1:
            return {TICKER: float(signal[1] * WEIGHT)}
        return None
