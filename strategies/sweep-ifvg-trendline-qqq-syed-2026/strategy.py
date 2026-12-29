"""Liquidity sweep, FVG inversion and trendline break on 15-minute QQQ and SPY.

Paper: Syed, A. R. (2026), "Sweep -> IFVG -> Trendline Break: A Refined
Three-Confirmation Intraday Strategy - Definition and Multi-Timeframe Evaluation
on NAS100", Zenodo. doi:10.5281/zenodo.24442588

Rules (meta.json "rules"):
1. Trade QQQ and SPY independently, each with the same logic, on 15-minute
   regular-hours bars (09:30-16:00 US Eastern). Bars from successive sessions are
   joined into one continuous series, and every bar count below is in these bars.
   Only completed bars are used.
2. ATR is Wilder's 14-bar Average True Range of the 15-minute bars.
3. A pivot low is a bar whose low is strictly below the lows of the 5 bars before
   and the 5 bars after it; a pivot high is the mirror on highs. A pivot is known
   only once the fifth bar after it has closed.
4. Long-side liquidity levels are: (a) the low of the most recent confirmed pivot
   low; (b) equal lows, the lower of the two most recent confirmed pivot lows when
   they differ by at most 0.1 x ATR of the current bar; (c) the previous regular
   session's low. Short-side levels are the mirror.
5. A level is used up as soon as any bar after it was set trades beyond it,
   whether or not that bar was a sweep. For a pivot level, bars after the pivot
   bar count; for the previous day's level, bars of the current session count.
6. Bullish sweep on bar s: the bar's low is below an unused long-side level and
   its close is above that level. It starts a long setup with sweep low Ps = that
   bar's low. A new sweep replaces an active setup (new s and Ps, confirmations
   reset) only if its low is below the current Ps. A bearish sweep is the mirror.
   Long and short setups are tracked separately.
7. Cancel a long setup if a bar after s closes below Ps, or if more than 30 bars
   have passed since s without a signal. Mirror for shorts.
8. A bearish fair value gap forms at bar t when low[t-2] - high[t] >= 0.1 x
   ATR[t]; its top is low[t-2]. A bullish gap for shorts is the mirror, with its
   bottom at high[t-2].
9. The long inversion confirmation occurs on a bar u, s <= u <= s+30, when
   close[u] > top and close[u-1] <= top for any bearish gap formed at bar
   t >= s-15 and t < u. Mirror for shorts.
10. Trendline for longs: take the two most recent pivot highs confirmed by the
    current bar. Only if the later one is lower, draw the line through them (in
    bar index) and extend it. The long trendline confirmation occurs on a bar u
    in s..s+30 when close[u] is above the line at u and close[u-1] is at or below
    the line at u-1. For shorts, use the two latest pivot lows with the later one
    higher, and a close crossing below the line.
11. A long signal fires at the close of the first bar by which both
    confirmations have occurred (in either order). It is traded only if that bar
    opens between 09:30 and 10:45 inclusive (decision times 09:45 to 11:00).
    Either way the setup then ends. Short signals are the mirror.
12. At a long signal, entry E = the signal bar's close, stop S = Ps - 0.1 x ATR
    of the signal bar, target T = E + 2 x (E - S). For a short, S = sweep high +
    0.1 x ATR and T = E - 2 x (S - E). The order fills one minute later.
13. Exits are checked at the close of every 15-minute bar after the signal bar.
    Close a long if the bar's low is at or below S (checked first) or its high is
    at or above T; mirror for a short.
14. There is no time stop: a position is held overnight until stop or target.
15. Risk 0.5% of NAV per trade: absolute weight = 0.005 / (|E - S| / E), capped
    at 1.0 per ETF. Positive for longs, negative for shorts. No resizing while
    the trade is open. Uninvested capital is cash.
16. At most one position per ETF: signals that arrive while that ETF has an open
    position are ignored, including on the bar where it exits. If a long and a
    short signal fire on the same bar, take neither.

Implementation notes
* No state is kept between calls. Setups are replayed from scratch over the
  REPLAY_BARS bars ending at the bar being examined. For an open position, the
  signal bar is the last bar ending at or before ctx.entry_date, and replaying
  the same bars gives back its E, S and T.
* Engine limit: the replay is exact for positions held up to
  lookback - REPLAY_BARS bars. Older ones are replayed on the shorter history
  available. If the signal bar has left the window, or the signal cannot be
  recovered, the position is closed, because S and T are unknown.
* Short logic is the long logic applied to mirrored prices (high' = -low,
  low' = -high, close' = -close). ATR is unchanged by the mirroring.
* A setup older than 30 bars is dropped before the current bar's sweep is
  checked, so it cannot block a new one.
* Stops and targets use bar highs and lows but are acted on only at the bar's
  close (a decision at "close" fills at the next open).
* Engine limit: gross exposure may not exceed 2. If a kept position has drifted
  above 1.0, a new entry in the other ETF is trimmed to fit.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

ATR_BARS = 14
PIVOT_BARS = 5
EQUAL_TOL_ATR = 0.1
GAP_MIN_ATR = 0.1
GAP_LOOKBACK = 15
SETUP_BARS = 30
STOP_ATR = 0.1
REWARD_RISK = 2.0
RISK_PER_TRADE = 0.005
MAX_WEIGHT = 1.0
MAX_GROSS = 2.0
REPLAY_BARS = 300
FIRST_ENTRY_MINUTE = 9 * 60 + 45   # bar ending 09:45 (opens 09:30)
LAST_ENTRY_MINUTE = 11 * 60        # bar ending 11:00 (opens 10:45)


def _wilder_atr(high: list[float], low: list[float], close: list[float]) -> list[float]:
    atr = [math.nan] * len(close)
    seed = 0.0
    for t in range(len(close)):
        true_range = high[t] - low[t]
        if t > 0:
            true_range = max(true_range, abs(high[t] - close[t - 1]), abs(low[t] - close[t - 1]))
        if t < ATR_BARS:
            seed += true_range
            if t == ATR_BARS - 1:
                atr[t] = seed / ATR_BARS
        else:
            atr[t] = (atr[t - 1] * (ATR_BARS - 1) + true_range) / ATR_BARS
    return atr


def _long_stop(
    high: list[float], low: list[float], close: list[float], atr: list[float], days: list
) -> float | None:
    """Stop price if a long signal fires on the last bar, else None."""
    pivot_lows: list[list] = []                 # last two: [bar, price, used]
    pivot_highs: list[tuple[int, float]] = []   # last two: (bar, price)
    gaps: list[tuple[int, float]] = []          # bearish gaps: (bar, top)
    previous_low = math.nan
    session_low = math.inf
    setup_bar: int | None = None
    sweep_low = math.nan
    inverted = False
    broke = False
    last = len(close) - 1

    for t in range(len(close)):
        if t > 0 and days[t] != days[t - 1]:
            previous_low = session_low
            session_low = math.inf

        # 1. Confirm the pivot five bars back.
        p = t - PIVOT_BARS
        if p >= PIVOT_BARS:
            if low[p] < min(low[p - PIVOT_BARS:p]) and low[p] < min(low[p + 1:t + 1]):
                pivot_lows = [*pivot_lows[-1:], [p, low[p], False]]
            if high[p] > max(high[p - PIVOT_BARS:p]) and high[p] > max(high[p + 1:t + 1]):
                pivot_highs = [*pivot_highs[-1:], (p, high[p])]

        if setup_bar is not None and t - setup_bar > SETUP_BARS:
            setup_bar = None

        # 2. Sweeps against levels unused before this bar, then mark used levels.
        levels = []
        if pivot_lows and not pivot_lows[-1][2]:
            levels.append(pivot_lows[-1][1])
        if len(pivot_lows) == 2:
            older, newer = pivot_lows
            if abs(older[1] - newer[1]) <= EQUAL_TOL_ATR * atr[t]:
                lower = older if older[1] <= newer[1] else newer
                if not lower[2]:
                    levels.append(lower[1])
        if not math.isnan(previous_low) and session_low >= previous_low:
            levels.append(previous_low)
        swept = any(low[t] < level < close[t] for level in levels)
        for pivot in pivot_lows:
            if low[t] < pivot[1]:
                pivot[2] = True
        session_low = min(session_low, low[t])

        if swept and (setup_bar is None or low[t] < sweep_low):
            setup_bar = t
            sweep_low = low[t]
            inverted = False
            broke = False

        # 3. Cancel on a close beyond the sweep extreme.
        if setup_bar is not None and t > setup_bar and close[t] < sweep_low:
            setup_bar = None

        # 4. Record a new bearish fair value gap.
        if t >= 2 and low[t - 2] - high[t] >= GAP_MIN_ATR * atr[t]:
            gaps.append((t, low[t - 2]))

        if setup_bar is None or t == 0:
            continue

        # 5. Inversion and trendline break.
        if not inverted:
            inverted = any(
                setup_bar - GAP_LOOKBACK <= bar < t and close[t] > top and close[t - 1] <= top
                for bar, top in gaps
            )
        if not broke and len(pivot_highs) == 2:
            (i1, h1), (i2, h2) = pivot_highs
            if h2 < h1:
                slope = (h2 - h1) / (i2 - i1)
                line_now = h2 + slope * (t - i2)
                line_before = h2 + slope * (t - 1 - i2)
                broke = close[t] > line_now and close[t - 1] <= line_before

        # 6. Signal: the setup ends either way.
        if inverted and broke:
            if t == last:
                return sweep_low - STOP_ATR * atr[t]
            setup_bar = None

    return None


def _signal_at(
    high: list[float], low: list[float], close: list[float], days: list, k: int
) -> tuple[float, float, float, float] | None:
    """(side, entry, stop, target) for the signal on bar k, else None."""
    start = max(0, k + 1 - REPLAY_BARS)
    h = high[start:k + 1]
    lo = low[start:k + 1]
    c = close[start:k + 1]
    d = days[start:k + 1]
    atr = _wilder_atr(h, lo, c)

    long_stop = _long_stop(h, lo, c, atr, d)
    short_stop = _long_stop([-x for x in lo], [-x for x in h], [-x for x in c], atr, d)
    if (long_stop is None) == (short_stop is None):
        return None   # no signal, or both directions at once

    side = 1.0 if long_stop is not None else -1.0
    stop = long_stop if long_stop is not None else -short_stop
    entry = c[-1]
    if not math.isfinite(stop) or side * (entry - stop) <= 0.0:
        return None
    target = entry + REWARD_RISK * (entry - stop)
    return side, entry, stop, target


class Strategy(BaseStrategy):
    universe = ["QQQ", "SPY"]
    rebalance = "I"
    decision_times = [f"{m // 60:02d}:{m % 60:02d}" for m in range(585, 946, 15)] + ["close"]
    bar = "15Min"
    fields = ["high", "low", "close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        orders: dict[str, float | None] = {ticker: None for ticker in self.universe}
        entries: dict[str, float] = {}

        for ticker in self.universe:
            bars = pd.DataFrame(
                {name: prices[name][ticker] for name in ("high", "low", "close")}
            ).dropna()
            if bars.empty:
                continue
            held = ctx.holdings.get(ticker, 0.0)

            if held != 0.0:
                if self._exit_due(bars, ctx.entry_date[ticker], held):
                    orders[ticker] = 0.0
                continue

            # A new entry needs the bar that has just closed, inside the window.
            end = bars.index[-1]
            minute = end.hour * 60 + end.minute
            if not FIRST_ENTRY_MINUTE <= minute <= LAST_ENTRY_MINUTE:
                continue
            if (
                end.date() != ctx.time.date()
                or minute != ctx.time.hour * 60 + ctx.time.minute
            ):
                continue

            signal = _signal_at(
                bars["high"].tolist(),
                bars["low"].tolist(),
                bars["close"].tolist(),
                list(bars.index.date),
                len(bars) - 1,
            )
            if signal is None:
                continue
            side, entry, stop, _ = signal
            risk_fraction = abs(entry - stop) / entry
            entries[ticker] = side * min(RISK_PER_TRADE / risk_fraction, MAX_WEIGHT)

        if entries:
            kept = sum(
                abs(weight) for ticker, weight in ctx.holdings.items() if orders[ticker] is None
            )
            wanted = sum(abs(weight) for weight in entries.values())
            scale = min(1.0, max(MAX_GROSS - kept, 0.0) / wanted)
            for ticker, weight in entries.items():
                orders[ticker] = float(weight * scale)

        if all(order is None for order in orders.values()):
            return None
        return orders

    def _exit_due(self, bars: pd.DataFrame, entered: pd.Timestamp, held: float) -> bool:
        """True if any bar after the signal bar has reached the stop or the target."""
        k = int((bars.index <= entered).sum()) - 1
        if k < 0:
            return True   # signal bar has left the window: S and T are unknown

        high = bars["high"].tolist()
        low = bars["low"].tolist()
        signal = _signal_at(high, low, bars["close"].tolist(), list(bars.index.date), k)
        side = 1.0 if held > 0.0 else -1.0
        if signal is None or signal[0] != side:
            return True   # signal cannot be recovered
        _, _, stop, target = signal

        for t in range(k + 1, len(high)):
            if side > 0.0:
                if low[t] <= stop or high[t] >= target:
                    return True
            elif high[t] >= stop or low[t] <= target:
                return True
        return False
