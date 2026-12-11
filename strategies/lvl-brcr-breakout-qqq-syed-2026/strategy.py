"""Lvl BRCR: breakouts through key daily levels on 15-minute QQQ bars.

Paper: Syed, A. R. (2026), "Lvl BRCR: Breakout, Retest, Continuation and
Rejection at Key Daily Levels - An Original Intraday Strategy and Indicator:
Definition and Multi-Timeframe Evaluation on NAS100", Zenodo.
doi:10.5281/zenodo.24500635

Rules (meta.json "rules"):
1. Data: QQQ 15-minute bars (open, high, low, close), regular hours 09:30-16:00
   US Eastern; daily bars built from the regular session.
2. Key levels for day t (computed before the session): previous session high and
   low (D1H, D1L), high and low of two sessions back (D2H, D2L), high and low of
   three sessions back (D3H, D3L), today's 09:30 open price (DO, available from
   the first bar), and the new-week gap edges: the last close of the previous
   week (WC) and the first open of the current week (WO). That gives nine levels;
   duplicates within 0.01% are merged.
3. Decision times: at every 15-minute bar close from 09:45 to 15:45 (each fill
   is one minute later), plus 'close-1' (15:59) to flatten.
4. Long breakout signal on a just-completed 15-minute bar: there is a level L
   with bar open < L < bar close, the body |close-open| is at least 60% of the
   bar range (high-low), and the range is greater than zero. Short breakout is
   the mirror case: open > L > close with the same body condition. If several
   levels are crossed, use the farthest one crossed (closest to the close).
5. Entry: only when flat, and no new entries at or after the 15:30 bar close.
   Long gets weight +1.0 and short gets weight -1.0 (100% of NAV). Entry price
   is the signal bar close.
6. Stop: the signal bar's low for a long (high for a short). Risk
   R = |entry - stop|; skip the trade if R < 0.05% of the entry price.
7. Targets: TP1, TP2 and TP3 are the next three distinct key levels beyond entry
   in the trade direction that are at least 0.5R away. Missing targets are
   filled with entry +/- 1R, 2R, 3R (the first unused multiple greater than the
   last target).
8. Management at each 15-minute decision, using the just-completed bar's close
   C. If C is through the stop (C <= stop for a long, C >= stop for a short),
   exit everything. Otherwise, when C reaches TP1, cut the position to 2/3 of
   its size and move the stop to the entry price (break-even). When C reaches
   TP2, cut to 1/3. When C reaches TP3, exit fully. Several targets may be hit
   on the same bar.
9. At 15:59 ('close-1') close any open position; no overnight holding. One trade
   at a time; after an exit, a new signal can be taken on a later bar of the
   same day.
10. Uninvested capital stays in cash at zero return.

Implementation notes
* No state is kept between calls. The open trade is rebuilt from ctx: the signal
  bar is the last 15-minute bar ending at or before ctx.entry_date (the fill one
  minute after the signal bar close); entry = that bar's close, stop = its low
  (long) or high (short), and targets come from the same day's levels. The bars
  after the signal bar are replayed through rule 8 to find the size before and
  after the current bar; a change is traded, otherwise None ("no change").
  Weights are therefore +/-1, +/-2/3, +/-1/3 or 0 of NAV.
* Stops and targets are close-based (checked on 15-minute bar closes only).
* Sessions are grouped by calendar date; at least three prior sessions and the
  previous week's last close must be in the window, otherwise no entry.
  A week starts on Monday; WO is the open of the current week's first session.
* Merging duplicates: levels are sorted and a level within 0.01% of the last
  kept (lower) level is dropped. The crossed level L only gates the signal; it
  does not change the stop or targets.
* "Beyond entry ... at least 0.5R away" is read as |L - entry| >= 0.5R on the
  trade's side. Fallback multiple k is the smallest integer with k*R greater than
  the last target's distance from entry.
* The 'close-1' decision is the only one not on a 15-minute boundary; there any
  position is closed. On early-close days 'close-1' flattens before the close.
* A position whose signal bar is not in today's session is closed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
BODY_FRAC = 0.60
MIN_RISK_FRAC = 0.0005       # 0.05% of entry price
TARGET_MIN_R = 0.5
MERGE_TOL = 0.0001           # 0.01%
LAST_ENTRY_MINUTE = 15 * 60 + 30   # no entries at or after the 15:30 bar close
N_PRIOR_DAYS = 3

DECISION_TIMES = [f"{h:02d}:{m:02d}" for h in range(9, 16) for m in (0, 15, 30, 45)
                  if (9 * 60 + 45) <= h * 60 + m <= (15 * 60 + 45)] + ["close-1"]


def _align(ts, idx: pd.DatetimeIndex) -> pd.Timestamp:
    """Express a timestamp on the same timezone basis as the bar index."""
    ts = pd.Timestamp(ts)
    if idx.tz is None:
        if ts.tz is not None:
            ts = ts.tz_convert("America/New_York").tz_localize(None)
    elif ts.tz is None:
        ts = ts.tz_localize(idx.tz)
    else:
        ts = ts.tz_convert(idx.tz)
    return ts


def _levels(bars: pd.DataFrame, day: pd.DatetimeIndex, today: pd.Timestamp) -> list[float] | None:
    """Rule 2: the nine key levels for today, sorted, duplicates merged."""
    grouped = bars.groupby(day)
    daily = pd.DataFrame({
        "o": grouped["o"].first(),
        "h": grouped["h"].max(),
        "l": grouped["l"].min(),
        "c": grouped["c"].last(),
    }).sort_index()
    prior = daily[daily.index < today]
    if len(prior) < N_PRIOR_DAYS or today not in daily.index:
        return None
    week_start = daily.index - pd.to_timedelta(daily.index.day_of_week, unit="D")
    cur_week = week_start[daily.index == today][0]
    prev_week = daily[(daily.index < today) & (week_start < cur_week)]
    this_week = daily[week_start == cur_week]
    if prev_week.empty or this_week.empty:
        return None
    vals = [prior["h"].iloc[-k] for k in (1, 2, 3)] + [prior["l"].iloc[-k] for k in (1, 2, 3)]
    vals += [daily.loc[today, "o"], prev_week["c"].iloc[-1], this_week["o"].iloc[0]]
    vals = [float(v) for v in vals]
    if not all(math.isfinite(v) for v in vals):
        return None
    kept: list[float] = []
    for v in sorted(vals):
        if not kept or v - kept[-1] > MERGE_TOL * abs(kept[-1]):
            kept.append(v)
    return kept


def _targets(levels: list[float], entry: float, risk: float, d: int) -> list[float]:
    """Rule 7: next three key levels at least 0.5R beyond entry, R-multiple fallbacks."""
    if d > 0:
        cands = sorted(v for v in levels if v - entry >= TARGET_MIN_R * risk)
    else:
        cands = sorted((v for v in levels if entry - v >= TARGET_MIN_R * risk), reverse=True)
    tps = cands[:3]
    while len(tps) < 3:
        last_dist = abs(tps[-1] - entry) if tps else 0.0
        k = math.floor(last_dist / risk + 1e-9) + 1
        tps.append(entry + d * k * risk)
    return tps


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["open", "high", "low", "close"]
    lookback = 300  # about 11 sessions of 15-minute bars

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = float(ctx.holdings.get(TICKER, 0.0) or 0.0)
        idx = prices.index
        if ctx.time is None or len(idx) == 0:
            return None
        now = _align(ctx.time, idx)
        if now.minute % 15 != 0:  # 'close-1': flatten (rule 9)
            return {TICKER: 0.0} if held != 0.0 else None
        if idx[-1] != now:
            return None
        bars = pd.DataFrame({
            "o": prices["open"][TICKER], "h": prices["high"][TICKER],
            "l": prices["low"][TICKER], "c": prices["close"][TICKER],
        }).astype(float)
        if bars.iloc[-1].isna().any():
            return None
        day = idx.normalize()
        today = day[-1]
        levels = _levels(bars, day, today)

        if held != 0.0:
            return self._manage(bars, day, today, levels, held, ctx)

        # Entry (rules 4-6)
        if levels is None or now.hour * 60 + now.minute >= LAST_ENTRY_MINUTE:
            return None
        o, h, l, c = (float(bars[k].iloc[-1]) for k in ("o", "h", "l", "c"))
        rng = h - l
        if not rng > 0.0 or abs(c - o) < BODY_FRAC * rng:
            return None
        if c > o and any(o < v < c for v in levels):
            d, stop = 1, l
        elif c < o and any(o > v > c for v in levels):
            d, stop = -1, h
        else:
            return None
        if abs(c - stop) < MIN_RISK_FRAC * c:
            return None
        return {TICKER: float(d)}

    def _manage(self, bars: pd.DataFrame, day: pd.DatetimeIndex, today: pd.Timestamp,
                levels: list[float] | None, held: float, ctx: Context) -> dict[str, float] | None:
        exit_all = {TICKER: 0.0}
        entered = ctx.entry_date.get(TICKER)
        if entered is None or levels is None:
            return exit_all
        idx = bars.index
        pos = int(idx.searchsorted(_align(entered, idx), side="right")) - 1
        if pos < 0 or day[pos] != today:
            return exit_all
        if pos >= len(idx) - 1:
            return None
        d = 1 if held > 0 else -1
        entry = float(bars["c"].iloc[pos])
        stop = float(bars["l"].iloc[pos] if d > 0 else bars["h"].iloc[pos])
        risk = abs(entry - stop)
        if not (risk > 0.0 and math.isfinite(risk)):
            return exit_all
        tps = _targets(levels, entry, risk, d)

        thirds = 3
        history: list[int] = []
        for i in range(pos + 1, len(idx)):
            c = float(bars["c"].iloc[i])
            if thirds > 0 and math.isfinite(c):
                if d * (c - stop) <= 0.0:
                    thirds = 0
                else:
                    if thirds > 2 and d * (c - tps[0]) >= 0.0:
                        thirds, stop = 2, entry
                    if thirds > 1 and d * (c - tps[1]) >= 0.0:
                        thirds = 1
                    if d * (c - tps[2]) >= 0.0:
                        thirds = 0
            history.append(thirds)

        before = history[-2] if len(history) >= 2 else 3
        after = history[-1]
        if before == 0 or after == 0:
            return exit_all
        if after == before:
            return None
        return {TICKER: float(d * after / 3.0)}
