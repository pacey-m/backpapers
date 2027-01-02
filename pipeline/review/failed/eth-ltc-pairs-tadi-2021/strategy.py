"""Ether-Litecoin cointegration pairs trading on minute bars.

Paper: Tadi, M. and Kortchmeski, I. (2021), "Evaluation of Dynamic
Cointegration-Based Pairs Trading Strategy in the Cryptocurrency Market",
Studies in Economics and Finance. doi:10.1108/sef-12-2020-0497 (arXiv:2109.10662)

Rules (meta.json "rules"):
1. Trade one fixed pair, Ether and Litecoin, each priced in bitcoin:
   ETH = ETH-USD / BTC-USD and LTC = LTC-USD / BTC-USD. The pair is never
   reselected and is traded in every week, with no cointegration or half-life
   filter.
2. Use 1-minute bar closes for the weights and the signals, and evaluate the
   signal at every minute of every UTC day. A missing minute carries the last
   price forward.
3. Weights are re-estimated once a week. A trading week starts on Wednesday
   00:00 UTC and lasts seven days. The formation window is the minute closes of
   the 90 days ending just before the week starts.
4. Run a Johansen procedure on the two price series over the formation window,
   with a constant, no trend and one lagged difference. Take the eigenvector with
   the largest eigenvalue, divide it by its smallest absolute element and round
   both elements to integers. The spread is S = w_ETH * ETH + w_LTC * LTC, with
   no intercept.
5. The Z-score window is one day, the last 1440 one-minute values of S including
   the current one. Z = (S - mean) / sample standard deviation, with the current
   week's weights applied to every value, including those from before the week
   started.
6. When flat, open a position once |Z| > 2: short the spread if Z > 2 and long
   the spread if Z < -2. Trades fill one minute after the signal.
7. Close the position when |Z| < 1. There is no stop-loss. If Z crosses the
   opposite entry threshold while a position is open, reverse it. Each week
   starts flat and any open position is closed when the week ends.
8. Long the spread means holding w_i units of each coin, short means -w_i units.
   leg_i = side * w_i * P_i / (|w_ETH| * ETH + |w_LTC| * LTC), side = +1 long and
   -1 short, P_i the coin's bitcoin price at entry. Gross exposure in bitcoin
   terms is 100% of NAV. The position is held unchanged until exit, and unused
   capital stays in cash.
9. A leg v in ETH or LTC is held as +v of NAV in that coin's US dollar pair and
   -v in BTC-USD. The BTC-USD weights of the two legs are netted.

Implementation notes
* The bar ending Wednesday 00:00 is the last formation bar. The decision at that
  time sends zero weights; the new hedge weights apply from 00:01. A position
  opened at or before the week start is also closed, should one survive.
* A week is skipped (flat) if fewer than 80% of the 129,600 formation minutes
  have a bar with a price for all three instruments, if a series cannot be
  filled from the start of the window, or if the smallest eigenvector element is
  numerically zero.
* The position's side is read from ctx.holdings (sign of the ETH leg against the
  sign of w_ETH), so the entry/exit state machine needs no memory of its own.
* P_i in rule 8 is the price on the signal bar, the latest known at the decision.
* A zero or non-finite standard deviation gives no signal.
* Speed: the hedge weights are estimated once a week. The rolling mean and
  standard deviation come from running sums of the spread (measured from its
  first value in the week's grid), extended by one value per minute. This is only
  a cache: on any call that does not follow the previous one by exactly one
  minute, the sums are rebuilt from the price window with the same arithmetic.
* lookback = 98 days of minutes: 90 days of formation, the 7-day week and one
  day to fill gaps at the start of the window.
* Legs are shrunk by 1e-12 so that rounding cannot push gross exposure above 2.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BTC, ETH, LTC = "BTC-USD", "ETH-USD", "LTC-USD"
DAY_MINUTES = 1440
WEEK_MINUTES = 7 * DAY_MINUTES
WEDNESDAY_OFFSET = 6 * DAY_MINUTES   # 1970-01-07 00:00, a Wednesday, in minutes since the epoch
FORMATION = 90 * DAY_MINUTES
MIN_REAL_SHARE = 0.80
Z_WINDOW = DAY_MINUTES
FILL_ROWS = 2 * DAY_MINUTES          # rows (or minutes) searched back to fill gaps
ENTRY_Z = 2.0
EXIT_Z = 1.0
SHRINK = 1.0 - 1e-12
ONE_MINUTE = np.timedelta64(1, "m")
ONE_DAY = pd.Timedelta(days=1)
DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(1, DAY_MINUTES)] + ["close"]


def on_minute_grid(times: np.ndarray, values: np.ndarray, end: np.datetime64, n: int) -> np.ndarray | None:
    """Closes on the ``n`` minutes ending at ``end``, each column carried forward; None if it cannot be filled."""
    grid = (end - np.arange(n - 1, -1, -1) * ONE_MINUTE).astype(times.dtype)
    out = np.empty((n, values.shape[1]))
    for j in range(values.shape[1]):
        real = np.isfinite(values[:, j]) & (values[:, j] > 0.0)
        position = np.searchsorted(times[real], grid, side="right") - 1
        if position.size == 0 or position[0] < 0:
            return None
        out[:, j] = values[real, j][position]
    return out


def johansen_weights(coins: np.ndarray) -> np.ndarray | None:
    """Integer hedge weights from the leading Johansen eigenvector (constant, one lagged difference)."""
    diff = np.diff(coins, axis=0)
    # Demeaning every series is the same as including the constant in each regression.
    current = diff[1:] - diff[1:].mean(axis=0)
    level = coins[1:-1] - coins[1:-1].mean(axis=0)
    lagged = diff[:-1] - diff[:-1].mean(axis=0)
    r0 = current - lagged @ np.linalg.lstsq(lagged, current, rcond=None)[0]
    r1 = level - lagged @ np.linalg.lstsq(lagged, level, rcond=None)[0]
    count = len(r0)
    s00 = r0.T @ r0 / count
    s11 = r1.T @ r1 / count
    s01 = r0.T @ r1 / count
    values, vectors = np.linalg.eig(np.linalg.solve(s11, s01.T) @ np.linalg.solve(s00, s01))
    vector = vectors[:, int(np.argmax(values.real))].real
    size = np.abs(vector)
    if not np.isfinite(size).all() or size.min() <= 1e-12 * size.max():
        return None
    return np.round(vector / size.min())


class Week:
    """Cached figures of one trading week."""

    def __init__(self, start: int, columns: list[int], hedge: tuple[float, float] | None) -> None:
        self.start = start                  # week start, minutes since the epoch
        self.columns = columns              # positions of BTC, ETH, LTC in ``prices``
        self.hedge = hedge                  # (w_ETH, w_LTC), or None when the week is skipped
        self.minute: int | None = None      # last minute included in the sums
        self.last = [0.0, 0.0, 0.0]         # latest BTC, ETH, LTC closes
        self.origin = 0.0                   # spread value the sums are measured from
        self.value = 0.0                    # latest spread minus origin
        self.sums: list[float] = []
        self.squares: list[float] = []


class Strategy(BaseStrategy):
    universe = [BTC, ETH, LTC]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "1Min"
    fields = ["close"]
    lookback = 98 * DAY_MINUTES

    def __init__(self) -> None:
        self._week: Week | None = None

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        now = (ctx.date + ONE_DAY if ctx.is_close else ctx.time).to_datetime64()
        minute = int(now.astype("datetime64[m]").astype(np.int64))
        since_start = (minute - WEDNESDAY_OFFSET) % WEEK_MINUTES
        if since_start == 0:
            return self._flat()

        start = minute - since_start
        if ctx.holdings:
            entered = ctx.entry_date.get(ETH)
            if entered is not None and entered.to_datetime64() <= np.datetime64(start, "m"):
                return self._flat()

        week = self._week
        if week is None or week.start != start:
            week = self._new_week(prices, start)
            self._week = week
        if week.hedge is None:
            return self._flat() if ctx.holdings else None

        if week.minute == minute - 1:
            self._extend(week, prices, now)
        elif not self._rebuild(week, prices, now, since_start):
            week.minute = None
            return None
        week.minute = minute

        end = since_start + Z_WINDOW
        total = week.sums[end] - week.sums[since_start]
        mean = total / Z_WINDOW
        variance = (week.squares[end] - week.squares[since_start] - total * mean) / (Z_WINDOW - 1)
        if not variance > 0.0:
            return None
        z = (week.value - mean) / math.sqrt(variance)

        w_eth, w_ltc = week.hedge
        held = ctx.holdings.get(ETH, 0.0)
        side = 0
        if held != 0.0:
            side = 1 if (held > 0.0) == (w_eth > 0.0) else -1

        if z > ENTRY_Z:
            target = -1
        elif z < -ENTRY_Z:
            target = 1
        elif abs(z) < EXIT_Z:
            target = 0
        else:
            target = side

        if target == side:
            return None
        if target == 0:
            return self._flat()

        btc_price, eth_price, ltc_price = week.last
        eth_coin, ltc_coin = eth_price / btc_price, ltc_price / btc_price
        gross = abs(w_eth) * eth_coin + abs(w_ltc) * ltc_coin
        eth = target * w_eth * eth_coin / gross * SHRINK
        ltc = target * w_ltc * ltc_coin / gross * SHRINK
        return {BTC: -(eth + ltc), ETH: eth, LTC: ltc}

    def _flat(self) -> dict[str, float]:
        return {ticker: 0.0 for ticker in self.universe}

    def _new_week(self, prices: pd.DataFrame, start: int) -> Week:
        """Estimate this week's hedge weights from the 90-day formation window."""
        columns = [prices.columns.get_loc(ticker) for ticker in self.universe]
        week_start = np.datetime64(start, "m")
        times = prices.index.values
        bounds = np.array([week_start - FORMATION * ONE_MINUTE, week_start]).astype(times.dtype)
        first, last = (int(i) for i in np.searchsorted(times, bounds, side="right"))
        if last - first < MIN_REAL_SHARE * FORMATION:
            return Week(start, columns, None)

        begin = max(first - FILL_ROWS, 0)
        values = prices.iloc[begin:last].to_numpy()[:, columns]
        formation = values[first - begin:]
        real = (np.isfinite(formation) & (formation > 0.0)).all(axis=1)
        if int(real.sum()) < MIN_REAL_SHARE * FORMATION:
            return Week(start, columns, None)

        grid = on_minute_grid(times[begin:last], values, week_start, FORMATION)
        if grid is None:
            return Week(start, columns, None)
        hedge = johansen_weights(grid[:, 1:] / grid[:, :1])
        if hedge is None:
            return Week(start, columns, None)
        return Week(start, columns, (float(hedge[0]), float(hedge[1])))

    def _rebuild(self, week: Week, prices: pd.DataFrame, now: np.datetime64, since_start: int) -> bool:
        """Running sums of the spread from 1439 minutes before the week start up to ``now``."""
        count = since_start + Z_WINDOW
        times = prices.index.values
        bound = (now - (count + FILL_ROWS) * ONE_MINUTE).astype(times.dtype)
        begin = int(np.searchsorted(times, bound, side="right"))
        values = prices.iloc[begin:].to_numpy()[:, week.columns]
        grid = on_minute_grid(times[begin:], values, now, count)
        if grid is None:
            return False
        coins = grid[:, 1:] / grid[:, :1]
        spread = week.hedge[0] * coins[:, 0] + week.hedge[1] * coins[:, 1]
        week.origin = float(spread[0])
        shifted = spread - week.origin
        week.value = float(shifted[-1])
        week.last = grid[-1].tolist()
        week.sums = [0.0] + np.cumsum(shifted).tolist()
        week.squares = [0.0] + np.cumsum(shifted * shifted).tolist()
        return True

    def _extend(self, week: Week, prices: pd.DataFrame, now: np.datetime64) -> None:
        """Add the minute ending at ``now``; a missing price carries the last one forward."""
        last = week.last
        if prices.index.values[-1] == now:
            row = prices.iloc[-1].to_numpy()
            for i, column in enumerate(week.columns):
                price = float(row[column])
                if math.isfinite(price) and price > 0.0:
                    last[i] = price
        w_eth, w_ltc = week.hedge
        value = w_eth * (last[1] / last[0]) + w_ltc * (last[2] / last[0]) - week.origin
        week.value = value
        week.sums.append(week.sums[-1] + value)
        week.squares.append(week.squares[-1] + value * value)
