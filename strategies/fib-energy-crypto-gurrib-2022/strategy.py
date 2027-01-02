"""Fibonacci retracement trading in energy crypto tokens.

Paper: Gurrib, I. (2022), "Technical Analysis, Energy Cryptos and Energy Equity
Markets", International Journal of Energy Economics and Policy 12(2), 249-267.
doi:10.32479/ijeep.11015

Rules (meta.json "rules"):
1. Trade two tokens, each on its own: SNC-USD and POWR-USD. Use daily closes on
   the crypto calendar (every UTC day); signals are decided at each day's close
   and traded at the next session's close.
2. Trend: each day, fit an ordinary least-squares line of the last 50 daily
   closes (including that day's) against time. A slope above zero marks the day
   as an uptrend, otherwise it is a downtrend (re-estimating the slope every day
   is our choice).
3. Swing points: a trend period is an unbroken run of days with the same trend
   label. H and L are the highest and lowest closes of the most recently
   completed period before the current one. While no period has yet been
   completed, treat the token as in a downtrend and take H and L from all its
   closes up to the previous day (our choice).
4. Levels, with D = H - L and the trend label of day t: in an uptrend the levels
   are support levels measured up from the low, level(r) = L + r*D; in a
   downtrend they are resistance levels measured down from the high,
   level(r) = H - r*D. Only r = 0.236 and r = 0.618 are used.
5. Signals on day t, comparing the closes of t-1 and t with the level in force on
   day t. Uptrend: buy if close(t-1) < level(0.236) < close(t); sell if
   close(t) < level(0.618) < close(t-1). Downtrend: buy if
   close(t-1) < level(0.618) < close(t); sell if
   close(t) < level(0.236) < close(t-1).
6. Positions accumulate: every buy signal adds one unit to that token and every
   sell signal removes one, so the net count can be positive, zero or negative.
   Units are only offset by opposite signals. Counting starts at zero on
   2018-01-01.
7. Sizing (our choice): one unit is 5% of NAV, so a token's target weight is
   0.05 times its net unit count. If the sum of absolute weights would exceed 2,
   scale all weights down proportionally to 2. Trade only on days when at least
   one token has a signal; otherwise leave positions unchanged. Unused capital
   stays in cash.

Implementation notes
* Trend labels, periods, levels and unit counts are rebuilt from the full price
  history at every call (expanding = True), so no state is kept.
* Each token uses its own non-missing, positive closes; nothing is forward-filled.
  "t-1" is the token's previous such close, and the 50-close regression runs
  over them. A token with no close on the decision date has no signal that day.
* The first run of trend labels (and any day before it) counts as "no period
  completed": it is treated as a downtrend whatever its slope. When that run
  ends, it is the first completed period.
* If D = 0 there is no signal. Crossings use strict inequalities.
* A token's data are taken to have ended for good after more than 30 days
  without a close (judged from data up to the decision date). Its weight is then
  0, and a position still held is closed even if there is no signal.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLOPE_WINDOW = 50
LOW_RATIO = 0.236
HIGH_RATIO = 0.618
UNIT_WEIGHT = 0.05
MAX_GROSS = 2.0
COUNT_START = pd.Timestamp("2018-01-01")
DEAD_AFTER_DAYS = 30


def _signals(close: np.ndarray) -> np.ndarray:
    """+1 (buy), -1 (sell) or 0 for every close of one token."""
    n = len(close)
    signal = np.zeros(n, dtype=int)
    if n < 2:
        return signal

    # Default (no completed period): downtrend, H and L from all earlier closes.
    up = np.zeros(n, dtype=bool)
    high = np.full(n, np.nan)
    low = np.full(n, np.nan)
    high[1:] = np.maximum.accumulate(close)[:-1]
    low[1:] = np.minimum.accumulate(close)[:-1]

    if n >= SLOPE_WINDOW:
        windows = np.lib.stride_tricks.sliding_window_view(close, SLOPE_WINDOW)
        time = np.arange(SLOPE_WINDOW) - (SLOPE_WINDOW - 1) / 2.0
        # Same sign as the OLS slope; subtracting the first close keeps a flat window at 0.
        rising = (windows - windows[:, :1]) @ time > 0.0
        starts = np.r_[0, np.flatnonzero(rising[1:] != rising[:-1]) + 1]
        if len(starts) > 1:
            labelled = close[SLOPE_WINDOW - 1:]
            run_high = np.maximum.reduceat(labelled, starts)
            run_low = np.minimum.reduceat(labelled, starts)
            run = np.repeat(np.arange(len(starts)), np.diff(np.r_[starts, len(labelled)]))
            later = run >= 1
            rows = np.flatnonzero(later) + SLOPE_WINDOW - 1
            up[rows] = rising[later]
            high[rows] = run_high[run[later] - 1]
            low[rows] = run_low[run[later] - 1]

    previous, current = close[:-1], close[1:]
    up, high, low = up[1:], high[1:], low[1:]
    spread = high - low
    level_low = np.where(up, low + LOW_RATIO * spread, high - LOW_RATIO * spread)
    level_high = np.where(up, low + HIGH_RATIO * spread, high - HIGH_RATIO * spread)
    buy_level = np.where(up, level_low, level_high)
    sell_level = np.where(up, level_high, level_low)

    buy = (spread > 0.0) & (previous < buy_level) & (buy_level < current)
    sell = (spread > 0.0) & (current < sell_level) & (sell_level < previous)
    signal[1:] = buy.astype(int) - sell.astype(int)
    return signal


class Strategy(BaseStrategy):
    universe = ["SNC-USD", "POWR-USD"]
    rebalance = "D"
    lookback = SLOPE_WINDOW
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        today = prices.index[-1]
        units: dict[str, int] = {}
        dead: list[str] = []
        has_signal = False

        for ticker in self.universe:
            closes = prices[ticker].dropna()
            closes = closes[closes > 0.0]
            if closes.empty or (today - closes.index[-1]).days > DEAD_AFTER_DAYS:
                dead.append(ticker)
                units[ticker] = 0
                continue
            signal = _signals(closes.to_numpy(dtype=float))
            counted = closes.index >= COUNT_START
            units[ticker] = int(signal[counted].sum())
            if closes.index[-1] == today and today >= COUNT_START and signal[-1] != 0:
                has_signal = True

        if not has_signal:
            to_close = [t for t in dead if t in ctx.holdings]
            if not to_close:
                return None
            return {t: (0.0 if t in to_close else None) for t in self.universe}

        target = {t: UNIT_WEIGHT * units[t] for t in self.universe}
        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            target = {t: w * MAX_GROSS / gross for t, w in target.items()}
        return {t: float(w) for t, w in target.items()}
