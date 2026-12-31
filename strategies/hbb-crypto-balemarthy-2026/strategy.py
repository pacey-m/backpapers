"""HBB stock-index spread rule transferred to crypto: ETH and LTC against Bitcoin.

Paper: Balemarthy, P. (2026), "Hurst-Filtered Mean Reversion in Stock-Index
Spreads: The HBB Model", Zenodo. doi:10.5281/zenodo.24166559
(The crypto version is the library's own transfer, not the paper's strategy.)

Rules (meta.json "rules"):
1. This is the library's transfer of the paper's stock-index rule to crypto. Work
   on 15-minute bars of ETH-USD, LTC-USD and BTC-USD on the 24/7 UTC calendar.
   Decide at the close of every bar (00:15, 00:30, ..., 23:45 and 24:00 UTC),
   with orders filled by the engine one minute later. Run two independent
   spreads: ETH against BTC and LTC against BTC. All window lengths below are
   counts of 15-minute bars.
2. For each spread, let Y be the log close of the coin and X the log close of
   BTC-USD. At every bar, fit an OLS regression with intercept of Y on X over the
   last 520 bars, including that bar.
3. At bar t use the slope b and intercept a fitted at bar t-1. The spread is
   s(t) = Y(t) - a - b*X(t), and each past bar keeps the value computed with its
   own previous-bar fit.
4. z(t) = (s(t) - mean of the last 26 spread values, including t) / their
   standard deviation (population form).
5. Hurst estimate: for each lag L in {1, 2, 4, 8}, m_L is the mean over the last
   260 bars of ((Y(i) - Y(i-L)) - b(i)*(X(i) - X(i-L)))^2, where b(i) is the
   previous-bar slope used at bar i. H = (3 ln m8 + ln m4 - ln m2 - 3 ln m1) /
   (20 ln 2), clipped to the range 0.05 to 0.95.
6. The Hurst filter passes when H is below the fixed cutoff of 0.45.
7. Half-life filter: over the last 260 bars, regress s(i) - s(i-1) on s(i-1)
   (with intercept) to get the slope lambda. If lambda < 0, the half-life is
   -ln 2 / lambda. The filter passes only if lambda < 0 and the half-life is
   below 130 bars.
8. Entry, only when the spread's position is flat and both filters pass: go long
   the spread if z(t-1) <= -2 and z(t) > -2; go short the spread if z(t-1) >= +2
   and z(t) < +2. Record the hedge slope b and the half-life at the entry bar.
9. Profit exit: close a long spread when z rises above -0.50; close a short
   spread when z falls below +0.75.
10. Time stop: close once the number of bars held since entry reaches the smaller
    of 130 and 3 times the entry half-life, rounded up.
11. Regime exit: close if the half-life filter no longer passes (half-life of 130
    bars or more, or lambda not negative).
12. Z-score stop: close a long spread if z is below -3.5 and a short spread if z
    is above +3.5. Any one of the four exits closes the trade, and the same
    spread cannot open a new trade on the bar it exits.
13. A long spread is long the coin and short b units of BTC per unit of coin,
    with b fixed at entry; a short spread is the reverse. Each spread gets a
    coin-leg weight of 0.5 of NAV, so a long spread is +0.5 in the coin and
    -0.5*b in BTC. Add up the BTC legs of both spreads. If the sum of absolute
    weights exceeds 2, scale all weights down to 2. A flat spread holds nothing.
    Send new targets only on bars where either spread opens or closes a trade;
    otherwise return no change.

Implementation notes
* No state is kept. A spread's direction is the sign of the coin's holding. Its
  entry bar is the last bar ending at or before ctx.entry_date, and the entry
  slope and half-life are recomputed from the history at that bar.
* Each spread uses the bars on which both its coin and BTC have a close; window
  lengths and bars held count those bars. A spread whose current bar is missing
  gets no entry or exit decision.
* When either spread trades, every open spread is re-sent at its standard size
  (coin 0.5, BTC -0.5 * entry b, before the gross cap).
* No entry until 781 bars are available (520 for the first fit plus 261 spread
  values for the filters). lookback = 1100 also covers the history needed at an
  entry bar up to 130 bars back. If an entry bar cannot be reconstructed because
  too many bars are missing, the spread is closed.
* A negative fitted b is used as is, so both legs then have the same sign.
* Exits are checked on 15-minute closes only (the z-score stop is close-based).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = ("ETH-USD", "LTC-USD")
HEDGE = "BTC-USD"
BAR_LENGTH = pd.Timedelta(minutes=15)
DECISION_TIMES = [f"{q // 4:02d}:{15 * (q % 4):02d}" for q in range(1, 96)] + ["close"]

REG_WINDOW = 520
Z_WINDOW = 26
FILTER_WINDOW = 260
LAGS = (1, 2, 4, 8)
MIN_BARS = REG_WINDOW + FILTER_WINDOW + 1

HURST_CUTOFF = 0.45
HURST_MIN = 0.05
HURST_MAX = 0.95
MAX_HALF_LIFE = 130.0
ENTRY_Z = 2.0
LONG_EXIT_Z = -0.50
SHORT_EXIT_Z = 0.75
STOP_Z = 3.5
MAX_HOLD = 130
HALF_LIFE_MULTIPLE = 3.0

COIN_WEIGHT = 0.5
MAX_GROSS = 2.0


def _lagged_fit(y: np.ndarray, x: np.ndarray, first: int, last: int) -> tuple[np.ndarray, np.ndarray]:
    """Slope b(i) and spread s(i) for bars first..last, each from the fit on bars i-520..i-1."""
    start = first - REG_WINDOW
    # Centring the segment keeps the running sums accurate; b and s are unaffected.
    xs = x[start:last + 1] - x[start:last + 1].mean()
    ys = y[start:last + 1] - y[start:last + 1].mean()

    def previous_mean(values: np.ndarray) -> np.ndarray:
        total = np.concatenate(([0.0], np.cumsum(values)))
        return (total[REG_WINDOW:-1] - total[:-REG_WINDOW - 1]) / REG_WINDOW

    mean_x = previous_mean(xs)
    mean_y = previous_mean(ys)
    var = previous_mean(xs * xs) - mean_x ** 2
    cov = previous_mean(xs * ys) - mean_x * mean_y
    slope = np.divide(cov, var, out=np.full_like(var, np.nan), where=var > 0.0)
    intercept = mean_y - slope * mean_x
    spread = ys[REG_WINDOW:] - intercept - slope * xs[REG_WINDOW:]
    return slope, spread


def _zscore(values: np.ndarray) -> float:
    std = float(values.std())
    if not std > 0.0:
        return math.nan
    return float((values[-1] - values.mean()) / std)


def _half_life(spread: np.ndarray) -> float:
    """Half-life in bars from 261 spread values; inf if lambda is not negative."""
    previous = spread[:-1]
    change = np.diff(spread)
    dev = previous - previous.mean()
    var = float((dev * dev).sum())
    if not var > 0.0:
        return math.inf
    lam = float((dev * change).sum()) / var
    return -math.log(2.0) / lam if lam < 0.0 else math.inf


def _hurst(y: np.ndarray, x: np.ndarray, slope: np.ndarray, end: int) -> float:
    """Hurst estimate at bar ``end``; ``slope`` holds b(i) for the last 260 bars."""
    bars = np.arange(end - FILTER_WINDOW + 1, end + 1)
    log_m = {}
    for lag in LAGS:
        diff = (y[bars] - y[bars - lag]) - slope * (x[bars] - x[bars - lag])
        m = float(np.mean(diff * diff))
        if not (math.isfinite(m) and m > 0.0):
            return math.nan
        log_m[lag] = math.log(m)
    h = (3.0 * log_m[8] + log_m[4] - log_m[2] - 3.0 * log_m[1]) / (20.0 * math.log(2.0))
    return min(max(h, HURST_MIN), HURST_MAX)


def _entry_signal(y: np.ndarray, x: np.ndarray) -> tuple[int, float]:
    """(direction, slope) of a new trade on the latest bar; direction 0 = none."""
    end = len(y) - 1
    _, recent = _lagged_fit(y, x, end - Z_WINDOW, end)
    z_now = _zscore(recent[1:])
    z_prev = _zscore(recent[:-1])
    if z_prev <= -ENTRY_Z and z_now > -ENTRY_Z:
        direction = 1
    elif z_prev >= ENTRY_Z and z_now < ENTRY_Z:
        direction = -1
    else:
        return 0, math.nan
    slope, spread = _lagged_fit(y, x, end - FILTER_WINDOW, end)
    if not _half_life(spread) < MAX_HALF_LIFE:
        return 0, math.nan
    if not _hurst(y, x, slope[1:], end) < HURST_CUTOFF:
        return 0, math.nan
    return direction, float(slope[-1])


def _exit_signal(y: np.ndarray, x: np.ndarray, direction: int, entry_bar: int, entry_half_life: float) -> bool:
    """Whether any of the four exits fires on the latest bar."""
    end = len(y) - 1
    max_hold = MAX_HOLD
    if math.isfinite(entry_half_life):
        max_hold = min(MAX_HOLD, math.ceil(HALF_LIFE_MULTIPLE * entry_half_life))
    if end - entry_bar >= max_hold:
        return True
    _, spread = _lagged_fit(y, x, end - FILTER_WINDOW, end)
    if not _half_life(spread) < MAX_HALF_LIFE:
        return True
    z = _zscore(spread[-Z_WINDOW:])
    if direction > 0:
        return z > LONG_EXIT_Z or z < -STOP_Z
    return z < SHORT_EXIT_Z or z > STOP_Z


class Strategy(BaseStrategy):
    universe = ["ETH-USD", "LTC-USD", "BTC-USD"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["close"]
    lookback = 1100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        # No bar at all for this decision: nothing is current, so nothing trades.
        if ctx.time is not None and ctx.time - prices.index[-1] >= BAR_LENGTH:
            return None

        open_spreads: dict[str, tuple[int, float]] = {}  # coin: (direction, entry b)
        traded = False
        for coin in COINS:
            pair = prices[[coin, HEDGE]].dropna()
            y = np.log(pair[coin].to_numpy(dtype=float))
            x = np.log(pair[HEDGE].to_numpy(dtype=float))
            current = len(pair) >= MIN_BARS and pair.index[-1] == prices.index[-1]
            position = ctx.holdings.get(coin, 0.0)

            if position != 0.0:
                direction = 1 if position > 0.0 else -1
                entry_bar = int((pair.index <= ctx.entry_date[coin]).sum()) - 1
                if entry_bar < MIN_BARS - 1:
                    traded = True
                    continue
                slope, spread = _lagged_fit(y, x, entry_bar - FILTER_WINDOW, entry_bar)
                if current and _exit_signal(y, x, direction, entry_bar, _half_life(spread)):
                    traded = True
                    continue
                open_spreads[coin] = (direction, float(slope[-1]))
            elif current:
                direction, entry_slope = _entry_signal(y, x)
                if direction != 0:
                    open_spreads[coin] = (direction, entry_slope)
                    traded = True

        if not traded:
            return None

        target = {ticker: 0.0 for ticker in self.universe}
        for coin, (direction, slope_at_entry) in open_spreads.items():
            target[coin] = COIN_WEIGHT * direction
            target[HEDGE] -= COIN_WEIGHT * direction * slope_at_entry

        gross = sum(abs(w) for w in target.values())
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0
        return {ticker: float(w * scale) for ticker, w in target.items()}
