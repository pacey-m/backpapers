"""Hurst-filtered Bollinger mean reversion of stocks hedged against the S&P 500 (HBB).

Paper: Balemarthy, P. (2026), "Hurst-Filtered Mean Reversion in Stock-Index
Spreads: The HBB Model", Zenodo. doi:10.5281/zenodo.24166559

Rules (meta.json "rules"):
1. Use 15-minute bars of the regular session (26 per full day). Decide at the
   close of every bar (09:45, 10:00, and so on every 15 minutes to 15:45, and at
   the close); orders fill one minute later, so a decision at the close fills at
   the next open. All lookbacks below count bars and run across session
   boundaries, overnight changes included.
2. Run the model separately for each of ten large US stocks: AAPL, GOOGL, MSFT,
   AMZN, META, BRK-B, JNJ, JPM, XOM and BAC. For each, Y is the natural log of
   the stock's bar close and X is the natural log of SPY's bar close.
3. At every bar, fit an OLS regression of Y on X with an intercept over the
   latest 520 bars. The hedge ratio b and intercept a used at bar t are the ones
   fitted on the 520 bars ending at bar t-1. The spread at bar t is
   Y_t - a - b*X_t; earlier spread values keep the coefficients that applied at
   their own bar.
4. The z-score is the current spread minus the mean of the last 26 spread values
   (current included), divided by their standard deviation (ddof=0).
5. Hurst estimate: for each lag L in 1, 2, 4 and 8, m_L is the average over the
   last 260 bars s of ((Y_s - Y_{s-L}) - b_s*(X_s - X_{s-L}))^2, where b_s is
   the hedge ratio that applied at bar s.
   H = (3 ln m8 + ln m4 - ln m2 - 3 ln m1) / (20 ln 2), clipped to 0.05..0.95.
6. The Hurst filter passes when H is strictly below 0.45.
7. Half-life: over the last 260 bars, regress (with an intercept) the one-bar
   change of the spread on the previous bar's spread; call the slope lambda. If
   lambda is negative the half-life is -ln(2)/lambda bars, otherwise it is
   undefined. The filter passes only if it is defined and below 130 bars.
8. Entry, only when that stock has no open trade: go long the spread if both
   filters pass and z crosses back above -2 (previous z <= -2, current z > -2).
   Go short if both pass and z crosses back below +2 (previous z >= 2,
   current z < 2).
9. Profit exit, at every bar while a trade is open: close a long when z > -0.50
   and a short when z < +0.75.
10. Time stop: close once the number of bars held reaches the smaller of 130 and
    ceil(3 * the half-life measured at the entry bar).
11. Regime exit: close if the half-life filter fails at the current bar.
12. Z-score stop: close a long when z < -3.5 and a short when z > +3.5. A trade
    closes on the first exit condition that is true, and the same stock cannot
    open a new trade on the bar where it closed one.
13. Sizing: each open trade has a gross exposure of 10% of NAV, fixed at entry.
    With d = +1 (long the spread) or -1 (short) and b the hedge ratio at the
    entry bar, the stock weight is 0.10*d/(1+|b|) and its SPY hedge is
    -0.10*d*b/(1+|b|). Keep these until exit. The SPY weight is the sum of the
    open hedges. Return no change on bars with no entry or exit.

Implementation notes
* No state is kept between calls. An open trade is read from ctx.holdings (its
  sign is d). Its entry (signal) bar is the last bar before ctx.entry_date, and
  the hedge ratio and half-life at that bar are recomputed from the window.
  Bars held are the actual bars after the signal bar.
* A stock that closes a trade still shows as held at that decision, so it cannot
  re-enter on the same bar.
* On a bar with an entry or exit, the other open trades are restated at their
  entry weights (which undoes any price drift), and SPY is set to the net hedge.
* Each stock is computed on the bars where both it and SPY have a price. If the
  latest bar is missing, no entry or exit is evaluated for that stock.
* Nothing is done for a stock until 781 aligned bars exist (520 for the
  regression plus 261 spread values for the half-life). lookback = 1050 covers
  this plus the longest holding period (130 bars). Should a held trade's entry
  bar ever be unrecoverable from the window, the trade is closed.
* The stops are checked on 15-minute bar closes only.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STOCKS = ["AAPL", "GOOGL", "MSFT", "AMZN", "META", "BRK-B", "JNJ", "JPM", "XOM", "BAC"]
HEDGE = "SPY"

REG_WINDOW = 520
Z_WINDOW = 26
STAT_WINDOW = 260
LAGS = (1, 2, 4, 8)
H_MIN, H_MAX = 0.05, 0.95
H_CUTOFF = 0.45
MAX_HALF_LIFE = 130.0
ENTRY_Z = 2.0
LONG_EXIT_Z = -0.50
SHORT_EXIT_Z = 0.75
STOP_Z = 3.5
MAX_HOLD = 130
HALF_LIFE_MULTIPLE = 3.0
TRADE_GROSS = 0.10

# First bar position (0-based) at which every quantity exists.
FIRST_BAR = REG_WINDOW + STAT_WINDOW

# 09:45, 10:00, ..., 15:45 and the session close.
DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(9 * 60 + 45, 16 * 60, 15)] + ["close"]


def _rolling_sum(values: np.ndarray, window: int) -> np.ndarray:
    total = np.concatenate(([0.0], np.cumsum(values)))
    return total[window:] - total[:-window]


def _spread(y: np.ndarray, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Spread and hedge ratio at every bar, using the fit ending one bar earlier."""
    # Centring improves precision and leaves the slope and the spread unchanged.
    yc = y - y.mean()
    xc = x - x.mean()
    sx = _rolling_sum(xc, REG_WINDOW)
    sy = _rolling_sum(yc, REG_WINDOW)
    var = _rolling_sum(xc * xc, REG_WINDOW) - sx * sx / REG_WINDOW
    cov = _rolling_sum(xc * yc, REG_WINDOW) - sx * sy / REG_WINDOW
    slope = np.divide(cov, var, out=np.full(len(var), np.nan), where=var > 0.0)
    intercept = (sy - slope * sx) / REG_WINDOW

    b = np.full(len(y), np.nan)
    a = np.full(len(y), np.nan)
    b[REG_WINDOW:] = slope[:-1]
    a[REG_WINDOW:] = intercept[:-1]
    return yc - a - b * xc, b


def _zscore(spread: np.ndarray, t: int) -> float:
    window = spread[t - Z_WINDOW + 1 : t + 1]
    std = float(window.std())
    if not std > 0.0:
        return math.nan
    return (float(spread[t]) - float(window.mean())) / std


def _hurst(y: np.ndarray, x: np.ndarray, b: np.ndarray, t: int) -> float:
    start = t - STAT_WINDOW + 1
    logs = []
    for lag in LAGS:
        dy = y[start : t + 1] - y[start - lag : t + 1 - lag]
        dx = x[start : t + 1] - x[start - lag : t + 1 - lag]
        moment = float(np.mean((dy - b[start : t + 1] * dx) ** 2))
        if not moment > 0.0:
            return math.nan
        logs.append(math.log(moment))
    m1, m2, m4, m8 = logs
    h = (3.0 * m8 + m4 - m2 - 3.0 * m1) / (20.0 * math.log(2.0))
    return min(max(h, H_MIN), H_MAX)


def _half_life(spread: np.ndarray, t: int) -> float | None:
    values = spread[t - STAT_WINDOW : t + 1]
    previous = values[:-1]
    change = np.diff(values)
    centred = previous - previous.mean()
    var = float(np.dot(centred, centred))
    if not var > 0.0:
        return None
    slope = float(np.dot(centred, change - change.mean())) / var
    if not slope < 0.0:
        return None
    return -math.log(2.0) / slope


def _half_life_passes(half_life: float | None) -> bool:
    return half_life is not None and half_life < MAX_HALF_LIFE


class Strategy(BaseStrategy):
    universe = ["AAPL", "GOOGL", "MSFT", "AMZN", "META", "BRK-B", "JNJ", "JPM", "XOM", "BAC", "SPY"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["close"]
    lookback = 1050

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        hedge_close = prices[HEDGE].to_numpy(dtype=float)
        open_trades: dict[str, tuple[int, float]] = {}  # stock -> (direction, entry hedge ratio)
        changed = False

        for stock in STOCKS:
            stock_close = prices[stock].to_numpy(dtype=float)
            valid = np.isfinite(stock_close) & np.isfinite(hedge_close)
            count = int(valid.sum())
            current = bool(valid[-1])
            position = ctx.holdings.get(stock, 0.0)

            if count <= FIRST_BAR:
                if position != 0.0:
                    changed = True  # entry bar cannot be recovered: close
                continue
            if position == 0.0 and not current:
                continue

            y = np.log(stock_close[valid])
            x = np.log(hedge_close[valid])
            spread, b = _spread(y, x)
            t = count - 1

            if position == 0.0:
                direction = self._entry_signal(y, x, b, spread, t)
                if direction != 0:
                    open_trades[stock] = (direction, float(b[t]))
                    changed = True
                continue

            direction = 1 if position > 0.0 else -1
            entry_bar = int(prices.index[valid].searchsorted(ctx.entry_date[stock], side="left")) - 1
            if entry_bar < FIRST_BAR or not math.isfinite(b[entry_bar]):
                changed = True  # entry bar cannot be recovered: close
                continue
            if current and self._exit_signal(spread, direction, entry_bar, t):
                changed = True
                continue
            open_trades[stock] = (direction, float(b[entry_bar]))

        if not changed:
            return None

        target = {ticker: 0.0 for ticker in self.universe}
        for stock, (direction, ratio) in open_trades.items():
            scale = TRADE_GROSS / (1.0 + abs(ratio))
            target[stock] = scale * direction
            target[HEDGE] -= scale * direction * ratio
        return target

    def _entry_signal(
        self, y: np.ndarray, x: np.ndarray, b: np.ndarray, spread: np.ndarray, t: int
    ) -> int:
        """+1 to go long the spread, -1 to go short, 0 for no entry."""
        previous_z = _zscore(spread, t - 1)
        z = _zscore(spread, t)
        if previous_z <= -ENTRY_Z and z > -ENTRY_Z:
            direction = 1
        elif previous_z >= ENTRY_Z and z < ENTRY_Z:
            direction = -1
        else:
            return 0
        if not _hurst(y, x, b, t) < H_CUTOFF:
            return 0
        if not _half_life_passes(_half_life(spread, t)):
            return 0
        return direction

    def _exit_signal(self, spread: np.ndarray, direction: int, entry_bar: int, t: int) -> bool:
        z = _zscore(spread, t)
        if direction > 0 and (z > LONG_EXIT_Z or z < -STOP_Z):
            return True
        if direction < 0 and (z < SHORT_EXIT_Z or z > STOP_Z):
            return True

        entry_half_life = _half_life(spread, entry_bar)
        limit = MAX_HOLD
        if entry_half_life is not None:
            limit = min(MAX_HOLD, math.ceil(HALF_LIFE_MULTIPLE * entry_half_life))
        if t - entry_bar >= limit:
            return True

        return not _half_life_passes(_half_life(spread, t))
