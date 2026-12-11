"""Crypto time-series momentum plus volatility-dormancy breakouts (BTC, ETH).

Paper: Krol, O. (2026), "Steretic Logic as a Risk Filter for Trend-Following
Trading Systems: Gains over Classical Rules and Limits of the Theory", Zenodo.
doi:10.5281/zenodo.24969583

Rules (meta.json "rules"):
1. Universe: BTC-USD and ETH-USD, daily closes on the 24/7 crypto calendar
   (every calendar day is a session). Decisions are made every day at the close.
2. Volatility proxy N: because only closes are available, the true range of
   day t is |close_t - close_{t-1}|. ATR20 is the simple mean of the last 20
   such daily ranges and ATR100 the mean of the last 100. N = ATR20, in price
   units.
3. Momentum leg (per asset): signal = +1 if today's close is above the close
   365 days earlier, else -1. Volatility = standard deviation of the last 60
   daily log returns times sqrt(365). Raw momentum weight =
   signal * 0.20 / volatility, capped at 0.5 in absolute value.
4. Momentum turnover band: keep yesterday's momentum weight unchanged unless
   the signal sign flipped or the new raw weight differs from yesterday's by
   more than 25% of yesterday's absolute weight. In those two cases switch to
   the new raw weight.
5. Breakout leg, entry (per asset, only when flat in this leg): go long if
   today's close is above the highest close of the previous 55 days (today
   excluded); go short if today's close is below the lowest close of the
   previous 55 days. The entry is allowed only if the dormancy condition
   holds: ATR20/ATR100, both computed with data up to and including
   yesterday, is at most 0.8. Otherwise the breakout is ignored.
6. Breakout leg, sizing (1% risk per trade): at entry, record the entry price
   P0 and N0 = ATR20 on the entry day. Breakout weight =
   direction * 0.01 * P0 / (2 * N0), capped at 0.5 in absolute value. The
   weight stays fixed while the trade is open.
7. Breakout leg, exit: exit a long trade when the close falls to or below
   P0 - 2*N0 (stop) or below the lowest close of the previous 20 days. Exit a
   short trade when the close rises to or above P0 + 2*N0 or above the highest
   close of the previous 20 days. After an exit the leg is flat and a new
   entry may be taken on a later day under the entry rule.
8. Each asset's target weight is its momentum weight plus its breakout weight;
   the two legs may offset each other.
9. If the sum of absolute target weights across both assets exceeds 2, scale
   all weights down proportionally so it equals 2. The remaining capital sits
   in cash, which earns nothing.
10. Before both assets have 366 days of history (ETH-USD starts 2017-11-09),
    hold no position.

Implementation notes
* No state is kept between calls. Both path-dependent pieces are rebuilt on
  every call by replaying the rules day by day over the ``lookback`` window:
  - momentum: the replay starts on the first window day with a close 365 days
    earlier, from the raw weight, then applies the turnover band each day;
  - breakout: the replay starts flat on the first window day with 101 valid
    ranges (so ATR100 up to yesterday exists). The state at the end of the
    replay is today's breakout position. Trades opened before the window
    starts are not seen (a truncation of the replay).
* P0 is the decision-day close (the signal close); N0 = ATR20 including the
  entry day's range. Stops and channel exits are close-based and are checked
  from the day after entry; an exit day allows no new entry (entry "on a later
  day"). If stop and channel exit both trigger, the trade simply exits.
* A zero or NaN ATR means no breakout entry. A zero 60-day volatility gives the
  capped momentum weight of 0.5 in the signal's direction. Volatility uses the
  sample standard deviation (ddof=1).
* "Signal flipped" compares the sign of the new raw weight with the sign of
  yesterday's (banded) weight.
* The full target weights are returned every day; missing or insufficient
  history gives an empty portfolio (rule 10).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_LAG = 365
VOL_WINDOW = 60
VOL_TARGET = 0.20
ANNUAL_DAYS = 365.0
MOM_CAP = 0.5
BAND = 0.25

BREAKOUT_ENTRY = 55
BREAKOUT_EXIT = 20
ATR_SHORT = 20
ATR_LONG = 100
DORMANCY_MAX = 0.8
RISK = 0.01
STOP_N = 2.0
BREAKOUT_CAP = 0.5

MAX_GROSS = 2.0


def _momentum_weight(c: np.ndarray) -> float:
    """Replay the banded momentum weight over the window; return today's."""
    n = len(c)
    logr = np.diff(np.log(c))  # logr[j] = log(c[j+1] / c[j])
    w: float | None = None
    for i in range(MOM_LAG, n):
        sig = 1.0 if c[i] > c[i - MOM_LAG] else -1.0
        vol = float(np.std(logr[i - VOL_WINDOW:i], ddof=1)) * math.sqrt(ANNUAL_DAYS)
        if vol > 0.0 and math.isfinite(vol):
            raw = sig * min(VOL_TARGET / vol, MOM_CAP)
        else:
            raw = sig * MOM_CAP
        if w is None:
            w = raw
        elif np.sign(raw) != np.sign(w) or abs(raw - w) > BAND * abs(w):
            w = raw
    return 0.0 if w is None else float(w)


def _breakout_weight(c: np.ndarray) -> float:
    """Replay the breakout leg over the window; return today's weight."""
    n = len(c)
    rng = np.empty(n)
    rng[0] = np.nan
    rng[1:] = np.abs(np.diff(c))  # rng[i] = |c[i] - c[i-1]|
    direction = 0
    p0 = n0 = 0.0
    weight = 0.0
    for i in range(ATR_LONG + 1, n):
        if direction == 0:
            atr20_y = float(np.mean(rng[i - ATR_SHORT:i]))
            atr100_y = float(np.mean(rng[i - ATR_LONG:i]))
            atr20_t = float(np.mean(rng[i - ATR_SHORT + 1:i + 1]))
            if not (math.isfinite(atr20_y) and math.isfinite(atr100_y)
                    and math.isfinite(atr20_t)) or atr100_y <= 0.0 or atr20_t <= 0.0:
                continue
            if atr20_y / atr100_y > DORMANCY_MAX:
                continue
            prev = c[i - BREAKOUT_ENTRY:i]
            if c[i] > prev.max():
                direction = 1
            elif c[i] < prev.min():
                direction = -1
            else:
                continue
            p0, n0 = float(c[i]), atr20_t
            weight = direction * min(RISK * p0 / (STOP_N * n0), BREAKOUT_CAP)
        else:
            prev = c[i - BREAKOUT_EXIT:i]
            if direction == 1:
                exit_now = c[i] <= p0 - STOP_N * n0 or c[i] < prev.min()
            else:
                exit_now = c[i] >= p0 + STOP_N * n0 or c[i] > prev.max()
            if exit_now:
                direction, weight = 0, 0.0
    return float(weight)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_LAG + 1:
            return {}
        target: dict[str, float] = {}
        for t in self.universe:
            c = prices[t].to_numpy(dtype=float)
            if not np.all(np.isfinite(c)) or np.any(c <= 0.0):
                return {}
            target[t] = _momentum_weight(c) + _breakout_weight(c)
        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            target = {t: w * scale for t, w in target.items()}
        return {t: float(w) for t, w in target.items()}
