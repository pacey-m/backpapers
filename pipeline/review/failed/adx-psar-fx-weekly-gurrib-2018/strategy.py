"""ADX plus Parabolic SAR trend system on USD currency pairs (weekly).

Paper: Gurrib, I. (2018), "Performance of the Average Directional Index as a
market timing tool for the most actively traded USD based currency pairs",
Banks and Bank Systems 13(3). doi:10.21511/bbs.13(3).2018.06

Rules (meta.json "rules"):
1. Universe: seven USD pairs, each with its own slice of 1/7 of NAV as maximum
   absolute weight.
2. Weekly decision on the last weekday of each week. Build weekly OHLC-like bars
   from the daily series: since only closes are available, use the weekly close
   as close, and the max/min of daily closes in the week as high/low.
3. Compute Wilder's ADX with period 14 weekly bars (+DI, -DI, smoothed DX),
   using these weekly high/low/close.
4. Compute the Parabolic SAR on the weekly bars with standard parameters:
   acceleration start 0.02, step 0.02, maximum 0.20. Start the SAR with at least
   100 weekly bars of history before the decision.
5. Signal per pair: if ADX > 20 and the weekly close is above the SAR, target
   +1/7; if ADX > 20 and the close is below the SAR, target -1/7; otherwise 0.
6. Exit rule: a position is closed when the SAR flips against it or ADX falls to
   20 or below; a short or long in the new direction is only opened if ADX > 20
   on that date.
7. Weights are positive for long base currency (e.g. long EUR_USD) and negative
   for short. Gross exposure is at most 1.

Implementation notes
* Weekly bars group daily closes by calendar week (Monday-Sunday); the current
  week's bar ends at the decision date. The engine's forced first decision may
  fall mid-week; there the partial current week is the latest bar. Bars are
  built with numpy (week number = days since a reference Monday // 7) instead
  of a pandas groupby, for speed.
* Wilder smoothing: the first value is the mean of the first 14 observations,
  then s = (s * 13 + x) / 14, for TR, +DM, -DM and for DX (giving ADX).
* SAR: trend initialised from the direction of the first two weekly closes
  (up if the second close is higher, otherwise down), SAR starting at the
  extreme of the first two bars opposite the trend and EP at the extreme in the
  trend direction. The SAR is kept beyond the previous two bars' low (uptrend)
  or high (downtrend); it reverses when a bar's low/high crosses it.
* Rule 6 follows from rule 5 recomputed every week: the target is the stateless
  signal, so a flip of the SAR or ADX <= 20 closes the position, and a new
  position needs ADX > 20. Targets are re-sent each week (drift is rebalanced).
* A pair with fewer than 100 weekly bars (or NaN data) is flat.
* lookback = 600 weekdays (about 120 weekly bars).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 7.0
ADX_PERIOD = 14
ADX_THRESHOLD = 20.0
AF_START = 0.02
AF_STEP = 0.02
AF_MAX = 0.20
MIN_WEEKS = 100


def _wilder(x: np.ndarray, n: int) -> np.ndarray:
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    s = float(np.mean(x[:n]))
    out[n - 1] = s
    for i in range(n, len(x)):
        s = (s * (n - 1) + float(x[i])) / n
        out[i] = s
    return out


def _adx(high: np.ndarray, low: np.ndarray, close: np.ndarray, n: int) -> float:
    if len(close) < 2 * n + 1:
        return float("nan")
    ph, pl, pc = high[:-1], low[:-1], close[:-1]
    h, l = high[1:], low[1:]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    up = h - ph
    down = pl - l
    plus_dm = np.where((up > down) & (up > 0), up, 0.0)
    minus_dm = np.where((down > up) & (down > 0), down, 0.0)
    s_tr = _wilder(tr, n)
    s_p = _wilder(plus_dm, n)
    s_m = _wilder(minus_dm, n)
    valid = ~np.isnan(s_tr)
    s_tr, s_p, s_m = s_tr[valid], s_p[valid], s_m[valid]
    safe_tr = np.where(s_tr > 0, s_tr, 1.0)
    plus_di = np.where(s_tr > 0, 100.0 * s_p / safe_tr, 0.0)
    minus_di = np.where(s_tr > 0, 100.0 * s_m / safe_tr, 0.0)
    di_sum = plus_di + minus_di
    safe_sum = np.where(di_sum > 0, di_sum, 1.0)
    dx = np.where(di_sum > 0, 100.0 * np.abs(plus_di - minus_di) / safe_sum, 0.0)
    adx = _wilder(dx, n)
    return float(adx[-1])


def _psar(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> float:
    hi = high.tolist()
    lo = low.tolist()
    up = close[1] > close[0]
    if up:
        sar = min(lo[0], lo[1])
        ep = max(hi[0], hi[1])
    else:
        sar = max(hi[0], hi[1])
        ep = min(lo[0], lo[1])
    af = AF_START
    for i in range(2, len(hi)):
        sar = sar + af * (ep - sar)
        if up:
            sar = min(sar, lo[i - 1], lo[i - 2])
            if lo[i] < sar:
                up, sar, ep, af = False, ep, lo[i], AF_START
            elif hi[i] > ep:
                ep, af = hi[i], min(af + AF_STEP, AF_MAX)
        else:
            sar = max(sar, hi[i - 1], hi[i - 2])
            if hi[i] > sar:
                up, sar, ep, af = True, ep, hi[i], AF_START
            elif lo[i] < ep:
                ep, af = lo[i], min(af + AF_STEP, AF_MAX)
    return float(sar)


def _week_starts(index: pd.DatetimeIndex) -> np.ndarray:
    ref = pd.Timestamp("2000-01-03")  # a Monday
    if index.tz is not None:
        ref = ref.tz_localize(index.tz)
    days = np.asarray((index.normalize() - ref).days, dtype=np.int64)
    week = days // 7
    change = np.empty(len(week), dtype=bool)
    if len(week) > 0:
        change[0] = True
        change[1:] = week[1:] != week[:-1]
    return np.flatnonzero(change)


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CHF", "USD_CAD"]
    rebalance = "W"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        starts = _week_starts(prices.index)
        n_rows = len(prices)
        out: dict[str, float] = {t: 0.0 for t in self.universe}
        if n_rows == 0 or len(starts) < MIN_WEEKS:
            return out
        ends = np.append(starts[1:] - 1, n_rows - 1)
        for t in self.universe:
            vals = prices[t].to_numpy(dtype=float)
            if not np.all(np.isfinite(vals)):
                continue
            high = np.maximum.reduceat(vals, starts)
            low = np.minimum.reduceat(vals, starts)
            close = vals[ends]
            adx = _adx(high, low, close, ADX_PERIOD)
            if not np.isfinite(adx) or adx <= ADX_THRESHOLD:
                continue
            sar = _psar(high, low, close)
            last = float(close[-1])
            if last > sar:
                out[t] = SLICE
            elif last < sar:
                out[t] = -SLICE
        return out
