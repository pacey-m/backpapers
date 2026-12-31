"""Weekly ADX and Parabolic SAR trend system on cross-asset futures.

Paper: Gurrib, I. (2018), "Performance of the Average Directional Index as a
market timing tool for the most actively traded USD based currency pairs",
Banks and Bank Systems 13(3), 58-70. doi:10.21511/bbs.13(3).2018.06

Rules (meta.json "rules"):
1. Trade 12 futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F,
   ZW=F and LE=F. Each has its own independent signal and a fixed slice of 1/12
   of NAV: +1/12 when long, -1/12 when short, 0 when flat (our choice of markets
   and weighting).
2. Decide on the last session of each week. Build weekly bars from daily
   settlement prices: the weekly close is the last settlement of the week, the
   weekly high is the highest daily settlement in the week and the weekly low is
   the lowest (our choice).
3. For each week t, +DM is H(t) - H(t-1) if that is positive and larger than
   L(t-1) - L(t), else 0. -DM is L(t-1) - L(t) if that is positive and larger
   than H(t) - H(t-1), else 0. True range is the largest of H(t) - L(t),
   |H(t) - C(t-1)| and |L(t) - C(t-1)|. Smooth +DM, -DM and true range over 14
   weeks with Wilder's method: start with the sum of the first 14 values, then
   new = previous - previous/14 + current. +DI and -DI are 100 times the
   smoothed +DM and -DM divided by the smoothed true range.
4. DX = 100 * |+DI - (-DI)| / (+DI + (-DI)). ADX starts as the simple average of
   the first 14 DX values, and after that ADX(t) = (13 * ADX(t-1) + DX(t)) / 14.
5. Compute Wilder's Parabolic SAR on the weekly highs and lows, with an
   acceleration factor starting at 0.02, rising by 0.02 at each new extreme and
   capped at 0.20 (our choice of parameters).
6. A buy signal occurs in week t if +DI crosses above -DI (+DI(t) > -DI(t) and
   +DI(t-1) <= -DI(t-1)), ADX(t) > 20 and the weekly close is above the SAR. A
   sell signal occurs if +DI crosses below -DI (+DI(t) < -DI(t) and
   +DI(t-1) >= -DI(t-1)), ADX(t) > 20 and the weekly close is below the SAR.
7. When a market is flat, a buy signal opens a long position and a sell signal
   opens a short one. A long is held until the next sell signal and a short
   until the next buy signal. That signal only closes the position, and the
   market stays flat until a later signal opens a new one (our reading of the
   paper's paired trades). There are no other exits or stops, and repeated
   signals in the direction already held are ignored.
8. Uninvested capital stays in cash. Because signals are infrequent, many slices
   can be flat at any time.

Implementation notes
* Weekly bars are calendar weeks (Monday to Sunday). A holiday week is shorter
  but still one bar. All indicators are recomputed from the whole window
  (lookback = 520 sessions, about two years) on every call.
* Position state: each market's state is the sign of its current holding, and
  only the latest week's signal is applied to it.
* First call only: the state is initialised by replaying the state machine from
  flat over the weekly bars in the window. The first call is recognised as one
  with no holdings that is not on a week-end (the engine's forced initial
  decision). The week still in progress is left out of that replay, so that it
  is processed at its week-end. If the forced decision falls on a week-end,
  there is no replay and only that week's signal is applied.
* If no market changes state, nothing is traded (None). Otherwise all 12 markets
  are set to sign * 1/12.
* Parabolic SAR start: the trend is up if the second weekly close is at least
  the first. The SAR starts at the first week's low (up) or high (down) and the
  extreme point at that week's high (up) or low (down). The SAR is limited so it
  does not go inside the prior two weeks' lows (uptrend) or highs (downtrend).
  It reverses when the week's low or high crosses it, taking the previous
  extreme point and resetting the acceleration factor.
* +DI + -DI = 0 gives DX = 0. A zero smoothed true range gives +DI = -DI = 0.
  No signal is possible before ADX exists (28 weekly bars). A market with no
  price on the decision date is flat.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = [
    "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F",
    "GC=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F",
]
SLICE = 1.0 / 12.0
PERIOD = 14
ADX_THRESHOLD = 20.0
AF_START = 0.02
AF_STEP = 0.02
AF_MAX = 0.20


def _weekly_bars(close: pd.Series) -> pd.DataFrame:
    daily = close.dropna()
    grouped = daily.groupby(daily.index.to_period("W"))
    return pd.DataFrame({"high": grouped.max(), "low": grouped.min(), "close": grouped.last()})


def _directional(
    high: np.ndarray, low: np.ndarray, close: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """+DI, -DI and ADX per weekly bar (NaN until defined)."""
    n = len(close)
    plus_di = np.full(n, np.nan)
    minus_di = np.full(n, np.nan)
    adx = np.full(n, np.nan)
    if n <= PERIOD:
        return plus_di, minus_di, adx

    # Element k of these arrays belongs to weekly bar k + 1.
    up = high[1:] - high[:-1]
    down = low[:-1] - low[1:]
    plus_dm = np.where((up > 0.0) & (up > down), up, 0.0)
    minus_dm = np.where((down > 0.0) & (down > up), down, 0.0)
    true_range = np.maximum(
        high[1:] - low[1:],
        np.maximum(np.abs(high[1:] - close[:-1]), np.abs(low[1:] - close[:-1])),
    )

    smooth_plus = float(plus_dm[:PERIOD].sum())
    smooth_minus = float(minus_dm[:PERIOD].sum())
    smooth_tr = float(true_range[:PERIOD].sum())
    dx = np.full(n, np.nan)
    for i in range(PERIOD, n):
        if i > PERIOD:
            smooth_plus = smooth_plus - smooth_plus / PERIOD + float(plus_dm[i - 1])
            smooth_minus = smooth_minus - smooth_minus / PERIOD + float(minus_dm[i - 1])
            smooth_tr = smooth_tr - smooth_tr / PERIOD + float(true_range[i - 1])
        plus_di[i] = 100.0 * smooth_plus / smooth_tr if smooth_tr > 0.0 else 0.0
        minus_di[i] = 100.0 * smooth_minus / smooth_tr if smooth_tr > 0.0 else 0.0
        total = plus_di[i] + minus_di[i]
        dx[i] = 100.0 * abs(plus_di[i] - minus_di[i]) / total if total > 0.0 else 0.0

    first = 2 * PERIOD - 1
    if n > first:
        adx[first] = dx[PERIOD:first + 1].mean()
        for i in range(first + 1, n):
            adx[i] = ((PERIOD - 1) * adx[i - 1] + dx[i]) / PERIOD
    return plus_di, minus_di, adx


def _parabolic_sar(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:
    n = len(close)
    out = np.full(n, np.nan)
    if n < 2:
        return out

    rising = bool(close[1] >= close[0])
    sar = float(low[0] if rising else high[0])
    extreme = float(high[0] if rising else low[0])
    factor = AF_START
    out[0] = sar
    for i in range(1, n):
        candidate = sar + factor * (extreme - sar)
        start = max(i - 2, 0)
        if rising:
            candidate = min(candidate, float(low[start:i].min()))
            if low[i] < candidate:
                rising = False
                sar = extreme
                extreme = float(low[i])
                factor = AF_START
            else:
                sar = candidate
                if high[i] > extreme:
                    extreme = float(high[i])
                    factor = min(factor + AF_STEP, AF_MAX)
        else:
            candidate = max(candidate, float(high[start:i].max()))
            if high[i] > candidate:
                rising = True
                sar = extreme
                extreme = float(high[i])
                factor = AF_START
            else:
                sar = candidate
                if low[i] < extreme:
                    extreme = float(low[i])
                    factor = min(factor + AF_STEP, AF_MAX)
        out[i] = sar
    return out


def _signals(bars: pd.DataFrame) -> list[int]:
    """+1 (buy), -1 (sell) or 0 for every weekly bar."""
    high = bars["high"].to_numpy(dtype=float)
    low = bars["low"].to_numpy(dtype=float)
    close = bars["close"].to_numpy(dtype=float)
    plus_di, minus_di, adx = _directional(high, low, close)
    sar = _parabolic_sar(high, low, close)

    signals = [0] * len(close)
    for i in range(2 * PERIOD - 1, len(close)):
        if not adx[i] > ADX_THRESHOLD:
            continue
        crossed_up = plus_di[i] > minus_di[i] and plus_di[i - 1] <= minus_di[i - 1]
        crossed_down = plus_di[i] < minus_di[i] and plus_di[i - 1] >= minus_di[i - 1]
        if crossed_up and close[i] > sar[i]:
            signals[i] = 1
        elif crossed_down and close[i] < sar[i]:
            signals[i] = -1
    return signals


def _step(state: int, signal: int) -> int:
    """Open from flat; an opposite signal only closes; otherwise keep."""
    if signal == 0:
        return state
    if state == 0:
        return signal
    if signal == -state:
        return 0
    return state


class Strategy(BaseStrategy):
    universe = MARKETS
    rebalance = "W"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        first_call = not ctx.holdings and not ctx.is_week_end
        target: dict[str, float] = {}
        changed = False

        for ticker in self.universe:
            held = ctx.holdings.get(ticker, 0.0)
            current = 1 if held > 0.0 else (-1 if held < 0.0 else 0)

            if pd.isna(prices[ticker].iloc[-1]):
                state = 0
            else:
                bars = _weekly_bars(prices[ticker])
                if first_call:
                    state = 0
                    # Leave out the week still in progress.
                    for signal in _signals(bars.iloc[:-1]):
                        state = _step(state, signal)
                else:
                    state = _step(current, _signals(bars)[-1])

            if state != current:
                changed = True
            target[ticker] = float(state * SLICE)

        return target if changed else None
