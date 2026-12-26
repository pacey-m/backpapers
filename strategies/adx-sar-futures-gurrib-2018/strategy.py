"""Weekly ADX and Parabolic SAR trend system on cross-asset futures.

Paper: Gurrib, I. (2018), "Performance of the Average Directional Index as a
market timing tool for the most actively traded USD based currency pairs",
Banks and Bank Systems 13(3). doi:10.21511/bbs.13(3).2018.06

Rules (meta.json "rules"):
1. Universe: the twelve futures ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F,
   ZC=F, ZS=F, ZW=F and LE=F. Each has a fixed slice of 1/12 of NAV in notional
   terms. Decisions are made on the last session of each week.
2. Weekly bars, built separately for each market from its daily settlement
   prices: for each calendar week, high = the largest daily settlement, low =
   the smallest, close = the last. The first week in the data window is dropped
   because it may be incomplete. A market with fewer than 60 weekly bars gets
   weight 0.
3. Directional movement, from the second bar on: up = high[t] - high[t-1] and
   down = low[t-1] - low[t]. +DM = up if up > down and up > 0, else 0. -DM =
   down if down > up and down > 0, else 0. True range TR = the largest of
   high[t] - low[t], |high[t] - close[t-1]| and |low[t] - close[t-1]|.
4. Wilder smoothing over 14 weeks for TR, +DM and -DM: the first smoothed value
   is the sum of the first 14 observations, then S[t] = S[t-1] - S[t-1]/14 +
   x[t]. +DI = 100 * S(+DM) / S(TR) and -DI = 100 * S(-DM) / S(TR); both are 0
   if S(TR) is 0.
5. DX = 100 * |+DI - (-DI)| / (+DI + (-DI)), or 0 if the denominator is 0. ADX:
   the first value is the simple mean of the first 14 DX values, then ADX[t] =
   (13 * ADX[t-1] + DX[t]) / 14.
6. Parabolic SAR on the weekly bars, with acceleration factor (AF) starting at
   0.02, rising by 0.02 at each new extreme point (EP), and capped at 0.20.
   Start at the second bar: the trend is up if close[2] >= close[1], otherwise
   down. In an up trend SAR = min(low[1], low[2]) and EP = max(high[1],
   high[2]). In a down trend SAR = max(high[1], high[2]) and EP = min(low[1],
   low[2]). AF = 0.02.
7. For each later bar in an up trend: first compute SAR = prior SAR + AF * (EP -
   prior SAR), and cap it at the lower of the two previous bars' lows. If this
   bar's low is below that SAR, the trend flips to down: SAR = max(EP, this
   bar's high), EP = this bar's low, AF = 0.02. Otherwise, if this bar's high
   exceeds EP, set EP to that high and add 0.02 to AF (maximum 0.20).
8. For each later bar in a down trend: compute SAR = prior SAR + AF * (EP -
   prior SAR), and raise it to at least the higher of the two previous bars'
   highs. If this bar's high is above that SAR, the trend flips to up: SAR =
   min(EP, this bar's low), EP = this bar's high, AF = 0.02. Otherwise, if this
   bar's low is below EP, set EP to that low and add 0.02 to AF (maximum 0.20).
9. Position of each market, rebuilt by stepping through the weekly bars in
   order, starting flat at the first bar that has an ADX value. At each bar,
   first apply the exit: close a long if the SAR trend is down, and close a
   short if the SAR trend is up.
10. Then, if flat (including just after an exit on the same bar), apply the
    entry: go long if ADX > 25, +DI > -DI and the SAR trend is up. Go short if
    ADX > 25, -DI > +DI and the SAR trend is down. Otherwise stay flat.
11. An open position is held until the SAR exit, even if ADX falls to 25 or
    below or the DI lines cross.
12. Target weight of each market = +1/12 if long, -1/12 if short, 0 if flat,
    reset to these values at every weekly rebalance. Unused slices are not
    redistributed, so gross exposure is at most 100% of NAV.

Implementation notes
* Weeks are W-FRI periods. Missing days are dropped per market before grouping,
  so a market without a price on the decision date uses its available bars.
* The latest bar is the week of the decision date. (On the engine's forced
  initial decision that week may be incomplete; it is used as it stands.)
* The indicators and the position path are recomputed from the whole window at
  every decision; no state is kept between calls.
* lookback = 700 sessions (about 145 weekly bars), which fits in the warm-up
  history and is well above the 60-bar minimum.
* In the code, bars are indexed from 0: rule bar 1 is index 0, the first
  smoothed values are at index 14 and the first ADX is at index 27.
* The SAR exit is checked on weekly bars built from daily settlements, only at
  the weekly decision.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 12.0
MIN_WEEKS = 60
PERIOD = 14
ADX_THRESHOLD = 25.0
AF_START = 0.02
AF_STEP = 0.02
AF_MAX = 0.20


def _weekly_bars(daily: pd.Series) -> pd.DataFrame:
    """Weekly high, low and close of daily settlements, without the first week."""
    clean = daily.dropna()
    bars = clean.groupby(clean.index.to_period("W-FRI")).agg(["max", "min", "last"])
    return bars.iloc[1:]


def _directional(
    high: list[float], low: list[float], close: list[float]
) -> tuple[list[float], list[float], list[float]]:
    """+DI (from index 14), -DI (from index 14) and ADX (from index 27)."""
    n = len(close)
    tr = [0.0] * n
    plus_dm = [0.0] * n
    minus_dm = [0.0] * n
    for t in range(1, n):
        up = high[t] - high[t - 1]
        down = low[t - 1] - low[t]
        plus_dm[t] = up if up > down and up > 0.0 else 0.0
        minus_dm[t] = down if down > up and down > 0.0 else 0.0
        tr[t] = max(high[t] - low[t], abs(high[t] - close[t - 1]), abs(low[t] - close[t - 1]))

    plus_di = [0.0] * n
    minus_di = [0.0] * n
    dx = [0.0] * n
    s_tr = sum(tr[1 : PERIOD + 1])
    s_plus = sum(plus_dm[1 : PERIOD + 1])
    s_minus = sum(minus_dm[1 : PERIOD + 1])
    for t in range(PERIOD, n):
        if t > PERIOD:
            s_tr = s_tr - s_tr / PERIOD + tr[t]
            s_plus = s_plus - s_plus / PERIOD + plus_dm[t]
            s_minus = s_minus - s_minus / PERIOD + minus_dm[t]
        if s_tr != 0.0:
            plus_di[t] = 100.0 * s_plus / s_tr
            minus_di[t] = 100.0 * s_minus / s_tr
        total = plus_di[t] + minus_di[t]
        if total != 0.0:
            dx[t] = 100.0 * abs(plus_di[t] - minus_di[t]) / total

    adx = [0.0] * n
    first = 2 * PERIOD - 1
    adx[first] = sum(dx[PERIOD : first + 1]) / PERIOD
    for t in range(first + 1, n):
        adx[t] = ((PERIOD - 1) * adx[t - 1] + dx[t]) / PERIOD
    return plus_di, minus_di, adx


def _sar_trend(high: list[float], low: list[float], close: list[float]) -> list[bool]:
    """Parabolic SAR trend (True = up) at each bar, defined from index 1."""
    n = len(close)
    trend = [False] * n
    up = close[1] >= close[0]
    if up:
        sar = min(low[0], low[1])
        ep = max(high[0], high[1])
    else:
        sar = max(high[0], high[1])
        ep = min(low[0], low[1])
    af = AF_START
    trend[1] = up

    for t in range(2, n):
        sar = sar + af * (ep - sar)
        if up:
            sar = min(sar, low[t - 1], low[t - 2])
            if low[t] < sar:
                up = False
                sar = max(ep, high[t])
                ep = low[t]
                af = AF_START
            elif high[t] > ep:
                ep = high[t]
                af = min(af + AF_STEP, AF_MAX)
        else:
            sar = max(sar, high[t - 1], high[t - 2])
            if high[t] > sar:
                up = True
                sar = min(ep, low[t])
                ep = high[t]
                af = AF_START
            elif low[t] < ep:
                ep = low[t]
                af = min(af + AF_STEP, AF_MAX)
        trend[t] = up
    return trend


def _position(bars: pd.DataFrame) -> int:
    """Current position (+1 long, -1 short, 0 flat) after stepping through the bars."""
    high = bars["max"].tolist()
    low = bars["min"].tolist()
    close = bars["last"].tolist()
    plus_di, minus_di, adx = _directional(high, low, close)
    trend_up = _sar_trend(high, low, close)

    position = 0
    for t in range(2 * PERIOD - 1, len(close)):
        if (position == 1 and not trend_up[t]) or (position == -1 and trend_up[t]):
            position = 0
        if position == 0 and adx[t] > ADX_THRESHOLD:
            if plus_di[t] > minus_di[t] and trend_up[t]:
                position = 1
            elif minus_di[t] > plus_di[t] and not trend_up[t]:
                position = -1
    return position


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F",
        "GC=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F",
    ]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for ticker in self.universe:
            bars = _weekly_bars(prices[ticker])
            if len(bars) < MIN_WEEKS:
                targets[ticker] = 0.0
                continue
            targets[ticker] = SLICE * _position(bars)
        return targets
