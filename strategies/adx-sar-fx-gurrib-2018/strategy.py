"""Weekly ADX and Parabolic SAR trend system on USD currency pairs.

Paper: Gurrib, I. (2018), "Performance of the Average Directional Index as a
market timing tool for the most actively traded USD based currency pairs",
Banks and Bank Systems 13(3), 58-70. doi:10.21511/bbs.13(3).2018.06

Rules (meta.json "rules"):
1. Trade six pairs independently: EUR_USD, USD_JPY, GBP_USD, AUD_USD, USD_CAD
   and USD_CHF. Each open position has a weight of +1/6 (long the pair) or -1/6
   (short the pair), and a pair with no position has weight 0 (equal weighting
   across pairs is our choice).
2. Decide on the last session of each week. Build weekly bars for each pair from
   its daily closes: the weekly high is the highest daily close of the week, the
   weekly low is the lowest, and the weekly close is the last (building the high
   and low from daily closes is our choice).
3. For each week compute directional movement. Let up = high minus the previous
   week's high and down = the previous week's low minus low. DM+ = up if
   up > down and up > 0, otherwise 0. DM- = down if down > up and down > 0,
   otherwise 0. True range = the largest of high minus low,
   |high minus previous close| and |low minus previous close|.
4. Apply Wilder's 14-week smoothing to true range, DM+ and DM-: start with the
   sum of the first 14 values, then new = previous - previous/14 + current.
   DI+ = 100 x smoothed DM+ / smoothed TR, and DI- likewise.
   DX = 100 x |DI+ - DI-| / (DI+ + DI-). ADX starts as the mean of the first 14
   DX values, then ADX = (13 x previous ADX + DX) / 14.
5. An ADX buy signal occurs in a week when DI+ crosses above DI- (DI+ <= DI- the
   week before and DI+ > DI- now) while ADX is above 20. A sell signal occurs
   when DI+ crosses below DI- (DI+ >= DI- the week before and DI+ < DI- now)
   while ADX is above 20.
6. Confirm each signal with the weekly Parabolic SAR (acceleration start 0.02,
   step 0.02, maximum 0.20; these settings are our choice). A buy counts only if
   the weekly close is above the SAR, and a sell only if the weekly close is
   below it.
7. Trades come in pairs. A pair with no position goes long on a confirmed buy or
   short on a confirmed sell. A long is closed to zero on a confirmed sell, and a
   short is closed to zero on a confirmed buy, without reversing in the same
   week. The next confirmed signal in a later week, in either direction, opens a
   new position. Signals in the same direction as an open position are ignored,
   and otherwise the position is left as it is. Every pair starts with no
   position.

Implementation notes
* Weeks are calendar weeks. The first week in the window may be partial, so it
  is dropped. Indicators are recomputed on every call from the remaining weeks.
* Only the current week's signal is acted on. The state of each pair (long,
  short or flat) is the sign of the held position.
* "Left as it is" is read as keeping the same direction. Following rule 1, open
  positions are reset to exactly +1/6 or -1/6 at each weekly decision.
* On a decision date that is not the last session of its week (the engine's
  forced first decision), nothing is traded.
* Parabolic SAR: the trend starts long if the second week's close is at or above
  the first's, otherwise short, with the SAR at the first week's low (long) or
  high (short) and the extreme point at the opposite end. A reversal needs the
  SAR to be strictly penetrated. The close is compared with the SAR in force for
  the current week, after any reversal.
* DX is 0 when DI+ + DI- is 0. A pair with fewer than 28 weekly bars (too few
  for an ADX value) gets no signal.
* lookback = 520 weekdays (about two years of weekly bars).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = ["EUR_USD", "USD_JPY", "GBP_USD", "AUD_USD", "USD_CAD", "USD_CHF"]
SLICE = 1.0 / 6.0
PERIOD = 14
ADX_LEVEL = 20.0
SAR_START = 0.02
SAR_STEP = 0.02
SAR_MAX = 0.20
MIN_WEEKS = 2 * PERIOD


def weekly_bars(closes: pd.Series) -> pd.DataFrame:
    """Weekly high, low and close from daily closes, without the first week."""
    weeks = closes.index.to_period("W-SUN")
    return closes.groupby(weeks).agg(["max", "min", "last"]).iloc[1:]


def directional(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """DI+ and DI- for every week, and the latest ADX. Needs MIN_WEEKS bars."""
    n = len(close)
    true_range = np.zeros(n)
    dm_plus = np.zeros(n)
    dm_minus = np.zeros(n)
    for i in range(1, n):
        up = high[i] - high[i - 1]
        down = low[i - 1] - low[i]
        dm_plus[i] = up if up > down and up > 0.0 else 0.0
        dm_minus[i] = down if down > up and down > 0.0 else 0.0
        true_range[i] = max(high[i] - low[i], abs(high[i] - close[i - 1]), abs(low[i] - close[i - 1]))

    di_plus = np.zeros(n)
    di_minus = np.zeros(n)
    dx = np.zeros(n)
    s_tr = float(true_range[1:PERIOD + 1].sum())
    s_plus = float(dm_plus[1:PERIOD + 1].sum())
    s_minus = float(dm_minus[1:PERIOD + 1].sum())
    for i in range(PERIOD, n):
        if i > PERIOD:
            s_tr = s_tr - s_tr / PERIOD + true_range[i]
            s_plus = s_plus - s_plus / PERIOD + dm_plus[i]
            s_minus = s_minus - s_minus / PERIOD + dm_minus[i]
        if s_tr > 0.0:
            di_plus[i] = 100.0 * s_plus / s_tr
            di_minus[i] = 100.0 * s_minus / s_tr
        total = di_plus[i] + di_minus[i]
        if total > 0.0:
            dx[i] = 100.0 * abs(di_plus[i] - di_minus[i]) / total

    first_adx = 2 * PERIOD - 1
    adx = float(dx[PERIOD:first_adx + 1].mean())
    for i in range(first_adx + 1, n):
        adx = ((PERIOD - 1) * adx + dx[i]) / PERIOD
    return di_plus, di_minus, float(adx)


def parabolic_sar(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> float:
    """Wilder's Parabolic SAR in force for the last bar."""
    is_long = bool(close[1] >= close[0])
    sar = float(low[0] if is_long else high[0])
    extreme = float(high[0] if is_long else low[0])
    accel = SAR_START
    for i in range(1, len(close)):
        sar = sar + accel * (extreme - sar)
        start = max(i - 2, 0)
        if is_long:
            sar = min(sar, float(low[start:i].min()))
            if low[i] < sar:
                is_long = False
                sar = extreme
                extreme = float(low[i])
                accel = SAR_START
            elif high[i] > extreme:
                extreme = float(high[i])
                accel = min(accel + SAR_STEP, SAR_MAX)
        else:
            sar = max(sar, float(high[start:i].max()))
            if high[i] > sar:
                is_long = True
                sar = extreme
                extreme = float(high[i])
                accel = SAR_START
            elif low[i] < extreme:
                extreme = float(low[i])
                accel = min(accel + SAR_STEP, SAR_MAX)
    return float(sar)


def confirmed_signal(closes: pd.Series) -> int:
    """This week's confirmed signal: +1 buy, -1 sell, 0 none."""
    bars = weekly_bars(closes)
    if len(bars) < MIN_WEEKS:
        return 0
    high = bars["max"].to_numpy(dtype=float)
    low = bars["min"].to_numpy(dtype=float)
    close = bars["last"].to_numpy(dtype=float)

    di_plus, di_minus, adx = directional(high, low, close)
    if not adx > ADX_LEVEL:
        return 0
    crossed_up = di_plus[-2] <= di_minus[-2] and di_plus[-1] > di_minus[-1]
    crossed_down = di_plus[-2] >= di_minus[-2] and di_plus[-1] < di_minus[-1]
    if not (crossed_up or crossed_down):
        return 0

    sar = parabolic_sar(high, low, close)
    if crossed_up and close[-1] > sar:
        return 1
    if crossed_down and close[-1] < sar:
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_JPY", "GBP_USD", "AUD_USD", "USD_CAD", "USD_CHF"]
    rebalance = "W"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not ctx.is_week_end:
            return None

        targets: dict[str, float] = {}
        for pair in PAIRS:
            held = ctx.holdings.get(pair, 0.0)
            side = 1 if held > 0.0 else (-1 if held < 0.0 else 0)
            signal = confirmed_signal(prices[pair].dropna())
            if side == 0:
                side = signal
            elif signal == -side:
                side = 0
            targets[pair] = float(side * SLICE)
        return targets
