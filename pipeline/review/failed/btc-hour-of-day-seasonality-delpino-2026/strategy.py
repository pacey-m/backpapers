"""BTC hour-of-day seasonality (best 4-hour UTC window).

Paper: Del Pino, M. M. (2026), "What Survives? A Pre-registered Evaluation of
30 Crypto Perpetual-Futures Anomalies for a Small Retail Account, with Costs,
Multiple Testing and Survivorship Controls", SSRN. doi:10.2139/ssrn.7745838

Rules (meta.json "rules"):
1. Data: 60-minute bars of BTC-USD on the UTC calendar. The hour-h return on a
   day is the close of the bar ending at (h+1):00 UTC divided by the close of
   the bar ending at h:00 UTC, minus 1. For h = 0, use the previous day's 24:00
   close as the starting price.
2. Estimation (once per day, at the 'close' decision = 24:00 UTC): for each UTC
   hour h = 0..23, compute the mean hour-h return over the trailing 365 days,
   ending with the day that just closed. Skip hours with missing bars.
3. For each start hour s = 0..20, compute the window score as the sum of the
   trailing mean returns of hours s, s+1, s+2 and s+3. Windows do not wrap
   past midnight.
4. Select the window s* with the highest score. The window is tradable for the
   coming day only if its score is greater than 0.005 (0.5%). If the score is
   0.005 or less, stay flat for the whole coming day.
5. Entry: if the window is tradable, set the target weight of BTC-USD to 1.0
   at decision time s*:00 UTC. If s* = 0, use the 'close' decision of the
   previous day, together with the estimation step.
6. Exit: at decision time (s*+4):00 UTC, set the target weight to 0. The
   latest exit is 24:00 UTC ('close'), used when s* = 20.
7. Decision times are 'close' and 01:00, ..., 23:00 UTC. At all other decision
   times, return no change. Outside the window, the account is in cash.
8. The first estimation requires 365 days of hourly history. Before that,
   stay flat.

Implementation notes
* No state is kept between calls. Instead, every decision re-runs the
  estimation on the bars up to the most recent midnight ("the day that just
  closed"). The estimate used during day D is therefore exactly the one made at
  the 'close' decision ending day D-1: both use the same data.
* Bars are indexed by their END time (UTC). A bar ending at E covers hour
  h = (E - 1h).hour. Its return needs the bar ending exactly one hour earlier;
  when that bar is missing, the observation is skipped (rule 2). An hour with
  no observations at all leaves every window containing it unscored.
* The trailing window is the 365 days ending at the cutoff midnight: bar ends
  in (cutoff - 365 days, cutoff]. Rule 8 is read as: the price history must
  reach back to cutoff - 365 days; otherwise flat. (The extraction note's extra
  "300 valid observations per hour" threshold is not in the rules and is not
  applied.)
* At the 'close' decision the cutoff is the end of the day that just closed
  (the last bar's end time rounded up to midnight). At HH:00 decisions it is
  that day's 00:00.
* 'close' decision: enter (weight 1.0) if the coming day's window is tradable
  with s* = 0; otherwise close any open position (this is the exit for
  s* = 20 and also clears any leftover), or return no change when flat.
* HH:00 decisions: entry at h = s*, exit at h = s*+4; on a non-tradable day an
  open position is closed at the first decision. Otherwise no change.
* Entry when already long (s* = 0 right after a previous s* = 20 window)
  keeps the position as is (None) instead of re-trading the drift.
* Ties between window scores go to the earliest start hour.
* A 'close' entry fills one minute into the next UTC day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
TRAIL_DAYS = 365
WINDOW_HOURS = 4
MIN_SCORE = 0.005
WEIGHT = 1.0
HOUR = pd.Timedelta(hours=1)


def _to_naive_utc(ts_index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    if ts_index.tz is not None:
        return ts_index.tz_convert("UTC").tz_localize(None)
    return ts_index


def _best_window(close: pd.Series, cutoff: pd.Timestamp) -> int | None:
    """Start hour s* of the tradable window for the day after ``cutoff``, or None."""
    idx = close.index
    start = cutoff - pd.Timedelta(days=TRAIL_DAYS)
    if len(idx) == 0 or idx[0] > start:
        return None
    prev = close.reindex(idx - HOUR).to_numpy(dtype=float)
    ret = pd.Series(close.to_numpy(dtype=float) / prev - 1.0, index=idx)
    ret = ret[(idx > start) & (idx <= cutoff)]
    ret = ret[np.isfinite(ret.to_numpy())]
    if ret.empty:
        return None
    hours = (ret.index - HOUR).hour
    means = ret.groupby(hours).mean().reindex(range(24))
    scores = means.rolling(WINDOW_HOURS).sum().shift(-(WINDOW_HOURS - 1))
    scores = scores.iloc[: 24 - WINDOW_HOURS + 1].dropna()
    if scores.empty:
        return None
    best = int(scores.idxmax())
    return best if float(scores[best]) > MIN_SCORE else None


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    decision_times = ["close"] + [f"{h:02d}:00" for h in range(1, 24)]
    bar = "60Min"
    fields = ["close"]
    lookback = 24 * (TRAIL_DAYS + 2)

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        idx = _to_naive_utc(pd.DatetimeIndex(prices.index))
        close = pd.Series(prices[TICKER].to_numpy(dtype=float), index=idx).dropna()
        held = float(ctx.holdings.get(TICKER, 0.0)) != 0.0
        if close.empty:
            return {TICKER: 0.0} if held else None

        if ctx.is_close:
            cutoff = close.index[-1].ceil("D")
            s_star = _best_window(close, cutoff)
            if s_star == 0:
                return None if held else {TICKER: WEIGHT}
            return {TICKER: 0.0} if held else None

        t = pd.Timestamp(ctx.time)
        if t.tzinfo is not None:
            t = t.tz_convert("UTC").tz_localize(None)
        cutoff = t.floor("D")
        hour = int(t.hour)
        s_star = _best_window(close[close.index <= cutoff], cutoff)

        if s_star is None:
            return {TICKER: 0.0} if held else None
        if hour == s_star:
            return None if held else {TICKER: WEIGHT}
        if hour == s_star + WINDOW_HOURS:
            return {TICKER: 0.0} if held else None
        return None
