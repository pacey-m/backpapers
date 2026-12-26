"""ADX and Parabolic SAR trend timing on major dollar pairs.

Paper: Gurrib, I. (2018), "Performance of the Average Directional Index as a
market timing tool for the most actively traded USD based currency pairs",
Banks and Bank Systems 13(3). doi:10.21511/bbs.13(3).2018.06

Rules (meta.json "rules"):
1. Universe: EUR_USD, USD_JPY, GBP_USD, AUD_USD, USD_CAD and USD_CHF. Each pair
   has its own slice of 1/6 of NAV and is handled independently. Decisions are
   made on the last session of each week.
2. Weekly bars: group all daily rates available up to the decision date by
   calendar week (weeks ending Friday). For each week, high = the highest daily
   close, low = the lowest daily close, close = the last daily close.
3. Directional movement for each weekly bar after the first: up = high -
   previous high; down = previous low - low. +DM = up if up > down and up > 0,
   else 0. -DM = down if down > up and down > 0, else 0. True range =
   max(high - low, |high - previous close|, |low - previous close|).
4. Wilder smoothing with N = 14 weeks: the first smoothed TR, +DM and -DM are
   the sums of the first 14 values; afterwards S = S - S/14 + new value.
   +DI = 100 * smoothed +DM / smoothed TR and -DI = 100 * smoothed -DM /
   smoothed TR (both 0 if smoothed TR is 0).
5. DX = 100 * |+DI - -DI| / (+DI + -DI), or 0 if the sum is 0. The first ADX is
   the simple mean of the first 14 DX values; afterwards
   ADX = (13 * previous ADX + DX) / 14.
6. Parabolic SAR on the same weekly bars, acceleration factor starting at 0.02,
   rising by 0.02 at each new extreme, capped at 0.20. Initialise at the second
   bar: uptrend if its close >= the first close, with SAR = lowest low of the
   two bars and extreme point (EP) = highest high of the two; otherwise
   downtrend, with SAR = highest high and EP = lowest low.
7. SAR update for each later bar: candidate = SAR + AF * (EP - SAR). In an
   uptrend, cap the candidate at the lows of the previous two bars (take the
   minimum); if the current low is below it, switch to a downtrend with
   SAR = old EP, EP = current low and AF = 0.02. Otherwise SAR = candidate and,
   if the current high exceeds EP, set EP to it and raise AF. A downtrend is the
   mirror image (floor the candidate at the previous two highs; flip if the
   current high is above it).
8. Position state is found by stepping through the weekly bars in order,
   starting flat, from the first bar where ADX exists. At each bar, first exit:
   close a long if the SAR is in a downtrend, and close a short if the SAR is in
   an uptrend.
9. Then, if flat (including right after an exit), enter long if ADX > 25,
   +DI > -DI and the SAR is in an uptrend. Enter short if ADX > 25, -DI > +DI
   and the SAR is in a downtrend. An open position is not closed merely because
   ADX falls below 25 or the DI lines cross.
10. The target weight of each pair is its state at the latest weekly bar: +1/6
    if long, -1/6 if short, 0 if flat. Gross exposure is therefore at most 1.

Implementation notes
* "All daily rates available" means the window passed by the engine
  (lookback = 700 weekdays, about 140 weekly bars). Indicators and position
  state are recomputed from that window on every decision, so no state is kept.
* The latest week is the last bar. The oldest week in the window may be partial,
  as may the latest one at the engine's forced initial decision; both are used
  as they are.
* NaN daily values are dropped per pair before the bars are built.
* A pair with fewer than 28 weekly bars has no ADX and gets weight 0.
* The SAR runs from the second bar, independently of the ADX warm-up. After a
  flip there is no further EP or AF update on the same bar.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = ["EUR_USD", "USD_JPY", "GBP_USD", "AUD_USD", "USD_CAD", "USD_CHF"]
SLICE = 1.0 / 6.0
N = 14
ADX_THRESHOLD = 25.0
AF_START = 0.02
AF_STEP = 0.02
AF_MAX = 0.20
MIN_BARS = 2 * N  # the first ADX exists at the 28th weekly bar


def _weekly_bars(daily: pd.Series) -> pd.DataFrame:
    weeks = daily.groupby(daily.index.to_period("W-FRI"))
    return pd.DataFrame({"high": weeks.max(), "low": weeks.min(), "close": weeks.last()})


def _directional(
    high: list[float], low: list[float], close: list[float]
) -> tuple[list[float], list[float], list[float]]:
    """+DI, -DI and ADX per bar (NaN until defined). Needs at least MIN_BARS bars."""
    size = len(close)
    plus_dm = [0.0] * size
    minus_dm = [0.0] * size
    true_range = [0.0] * size
    for i in range(1, size):
        up = high[i] - high[i - 1]
        down = low[i - 1] - low[i]
        plus_dm[i] = up if up > down and up > 0.0 else 0.0
        minus_dm[i] = down if down > up and down > 0.0 else 0.0
        true_range[i] = max(
            high[i] - low[i], abs(high[i] - close[i - 1]), abs(low[i] - close[i - 1])
        )

    plus_di = [float("nan")] * size
    minus_di = [float("nan")] * size
    dx = [float("nan")] * size
    s_tr = sum(true_range[1 : N + 1])
    s_plus = sum(plus_dm[1 : N + 1])
    s_minus = sum(minus_dm[1 : N + 1])
    for i in range(N, size):
        if i > N:
            s_tr = s_tr - s_tr / N + true_range[i]
            s_plus = s_plus - s_plus / N + plus_dm[i]
            s_minus = s_minus - s_minus / N + minus_dm[i]
        plus_di[i] = 100.0 * s_plus / s_tr if s_tr > 0.0 else 0.0
        minus_di[i] = 100.0 * s_minus / s_tr if s_tr > 0.0 else 0.0
        total = plus_di[i] + minus_di[i]
        dx[i] = 100.0 * abs(plus_di[i] - minus_di[i]) / total if total > 0.0 else 0.0

    adx = [float("nan")] * size
    first = MIN_BARS - 1
    adx[first] = sum(dx[N : first + 1]) / N
    for i in range(first + 1, size):
        adx[i] = ((N - 1) * adx[i - 1] + dx[i]) / N
    return plus_di, minus_di, adx


def _sar_uptrend(high: list[float], low: list[float], close: list[float]) -> list[bool]:
    """Parabolic SAR trend direction per bar (True = uptrend), from the second bar."""
    size = len(close)
    trend = [False] * size
    up = close[1] >= close[0]
    sar = min(low[0], low[1]) if up else max(high[0], high[1])
    ep = max(high[0], high[1]) if up else min(low[0], low[1])
    af = AF_START
    trend[1] = up
    for i in range(2, size):
        candidate = sar + af * (ep - sar)
        if up:
            candidate = min(candidate, low[i - 1], low[i - 2])
            if low[i] < candidate:
                up, sar, ep, af = False, ep, low[i], AF_START
            else:
                sar = candidate
                if high[i] > ep:
                    ep = high[i]
                    af = min(af + AF_STEP, AF_MAX)
        else:
            candidate = max(candidate, high[i - 1], high[i - 2])
            if high[i] > candidate:
                up, sar, ep, af = True, ep, high[i], AF_START
            else:
                sar = candidate
                if low[i] < ep:
                    ep = low[i]
                    af = min(af + AF_STEP, AF_MAX)
        trend[i] = up
    return trend


def _position(daily: pd.Series) -> int:
    """State at the latest weekly bar: +1 long, -1 short, 0 flat."""
    bars = _weekly_bars(daily)
    if len(bars) < MIN_BARS:
        return 0
    high = bars["high"].tolist()
    low = bars["low"].tolist()
    close = bars["close"].tolist()
    plus_di, minus_di, adx = _directional(high, low, close)
    uptrend = _sar_uptrend(high, low, close)

    state = 0
    for i in range(MIN_BARS - 1, len(close)):
        if (state == 1 and not uptrend[i]) or (state == -1 and uptrend[i]):
            state = 0
        if state == 0 and adx[i] > ADX_THRESHOLD:
            if plus_di[i] > minus_di[i] and uptrend[i]:
                state = 1
            elif minus_di[i] > plus_di[i] and not uptrend[i]:
                state = -1
    return state


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_JPY", "GBP_USD", "AUD_USD", "USD_CAD", "USD_CHF"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {pair: SLICE * _position(prices[pair].dropna()) for pair in PAIRS}
