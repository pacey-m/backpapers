"""Sweep, inverted fair value gap and trendline break on GLD, TLT and USO.

Paper: Syed, A. R. (2026), "Sweep → IFVG → Trendline Break: A Refined
Three-Confirmation Intraday Strategy - Definition and Multi-Timeframe Evaluation
on NAS100", Zenodo. doi:10.5281/zenodo.24442588

Rules (meta.json "rules"):
1. Run each of GLD, TLT and USO separately on 15-minute regular-hours bars
   (09:30-16:00 US Eastern), treated as one continuous series across days.
   Decide at the close of every bar (09:45, 10:00, and so on every 15 minutes to
   15:45, and at the close); orders fill one minute later.
2. Compute on every bar the 14-period Wilder average true range (ATR). A pivot
   low is a bar whose low is below the lows of the 5 bars before and the 5 bars
   after it; a pivot high is the mirror. A pivot can be used only once the 5th
   later bar has closed.
3. Liquidity levels for longs are: the low of the most recent confirmed pivot
   low; the lower of the two most recent confirmed pivot lows when they are
   within 0.1 ATR of each other; and the previous regular session's low. Any bar
   that trades below a level removes that level, so each can be swept only once.
   The paper's Asia and London session lows are left out.
4. A bullish sweep is a bar whose low is below an active level and whose close is
   back above that level. It starts a long setup and records the bar's low as the
   sweep low.
5. A deeper sweep before a signal replaces the earlier one (new sweep low, new
   start bar, confirmations reset (our choice)). Cancel the setup if a later bar
   closes below the sweep low, or if more than 30 bars pass since the sweep
   without a signal.
6. A bearish fair value gap exists at bar t when the low of bar t-2 minus the
   high of bar t is at least 0.1 ATR at bar t; its top is the low of bar t-2.
   The inversion confirmation happens when, on the sweep bar or later, a close
   moves above the top of such a gap while the prior close was at or below it.
   Only gaps formed no earlier than 15 bars before the sweep bar count.
7. Take the two most recent confirmed pivot highs. Only if the newer one is
   lower than the older one, draw the straight line through them (in bar index)
   and extend it. The trendline confirmation happens when, on the sweep bar or
   later, the close is above the line and the prior close was at or below the
   line.
8. A long signal occurs on the first bar by which both confirmations have
   happened (in either order), within 30 bars of the sweep, and only if that bar
   opens inside the New York killzone before 11:00 (bars opening 09:30 to 10:45,
   decisions 09:45 to 11:00). If both are completed on a bar outside this window,
   the setup ends without a trade (our choice). The setup also ends once it has
   signalled.
9. Every signal opens its own trade. Entry E is the signal bar's close, stop S
   is the sweep low minus 0.1 ATR of the signal bar, and target
   T = E + 2 x (E - S). From the next bar on, that trade is closed when a bar's
   low is at or below its S or its high is at or above its T (the stop counts
   first if both). There is no time stop and trades are held overnight until one
   of the two is hit.
10. Shorts are the exact mirror: a sweep of a pivot high, equal highs or the
    previous session high with a close back below; inversion of a bullish gap
    (low of bar t minus high of bar t-2 at least 0.1 ATR, close crossing below
    the high of bar t-2); a close crossing below a rising line through the two
    most recent confirmed pivot lows (newer higher than older);
    S = sweep high + 0.1 ATR of the signal bar; T = E - 2 x (S - E).
11. Size each trade so that a move from its E to its S loses 0.5% of NAV:
    size = 0.005 / (|E - S| / E), positive for longs and negative for shorts,
    fixed at entry. Cash is left idle.
12. Signals are taken whether or not earlier trades in the same ETF are still
    open, in either direction. Each ETF's target weight is the signed sum of the
    sizes of its open trades, limited to between -2/3 and +2/3 of NAV (the cap
    is our choice). Change the weight only when a trade in that ETF opens or
    closes.

Implementation notes
* No state is kept between calls: setups, levels and open trades are replayed
  bar by bar over the window on every decision. Shorts run the long logic on
  mirrored prices (high' = -low, low' = -high, close' = -close), which leaves the
  ATR unchanged.
* lookback = 700 bars (about 27 sessions). No signal is taken in the first 130
  bars of the window, so that the ATR, pivots and previous-session level have
  settled. A trade still open after about 570 bars therefore drops out of the
  replay; it is then ignored from the next open or close in that ETF.
* Only signals from 2018 onward open trades, so trades from the warm-up period
  are never entered late.
* A "deeper" sweep is a sweep bar whose low is below the current sweep low.
* Sweeps are tested against levels known before the bar (pivots confirmed by the
  previous close). The trendline uses pivots confirmed by the current close.
  The equal-lows test uses the current bar's ATR.
* Stops and targets are tested on each 15-minute bar's high and low, and the
  exit fills after that bar closes, not at the stop or target price.
* An ETF's weight is re-sent only on a bar where one of its trades opens or
  closes; other ETFs are kept. Only if drifted kept positions would take gross
  exposure above the engine's limit of 2 are those above 2/3 trimmed to 2/3.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ATR_PERIOD = 14
PIVOT_BARS = 5
EQUAL_ATR = 0.1
GAP_ATR = 0.1
STOP_ATR = 0.1
GAP_LOOKBACK = 15
MAX_SETUP_BARS = 30
REWARD_RISK = 2.0
RISK_PER_TRADE = 0.005
CAP = 2.0 / 3.0
MAX_GROSS = 2.0
# Bar END times, in minutes after midnight: bars opening 09:30 to 10:45.
KILLZONE_FIRST_END = 9 * 60 + 45
KILLZONE_LAST_END = 11 * 60
WARMUP_BARS = 130
START_YEAR = 2018
DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(9 * 60 + 45, 15 * 60 + 46, 15)] + ["close"]


def _wilder_atr(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> list[float]:
    prev_close = np.concatenate((close[:1], close[:-1]))
    true_range = np.maximum(high - low, np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)))
    atr = [math.nan] * len(true_range)
    if len(true_range) >= ATR_PERIOD:
        value = float(true_range[:ATR_PERIOD].mean())
        atr[ATR_PERIOD - 1] = value
        for i, x in enumerate(true_range[ATR_PERIOD:].tolist(), start=ATR_PERIOD):
            value = (value * (ATR_PERIOD - 1) + x) / ATR_PERIOD
            atr[i] = value
    return atr


def _pivot_lows(low: np.ndarray) -> list[bool]:
    """True where the low is strictly below the 5 lows on each side."""
    pivot = np.zeros(len(low), dtype=bool)
    pivot[PIVOT_BARS:-PIVOT_BARS] = True
    for k in range(1, PIVOT_BARS + 1):
        pivot[k:] &= low[k:] < low[:-k]
        pivot[:-k] &= low[:-k] < low[k:]
    return pivot.tolist()


def _replay_longs(
    high: np.ndarray,
    low: np.ndarray,
    close: np.ndarray,
    atr: list[float],
    new_session: list[bool],
    in_killzone: list[bool],
    countable: list[bool],
) -> tuple[float, bool]:
    """Replay the long rules.

    Returns the summed size of the trades open after the last bar, and whether
    a trade opened or closed on the last bar.
    """
    pivot_low = _pivot_lows(low)
    pivot_high = _pivot_lows(-high)
    h, l, c = high.tolist(), low.tolist(), close.tolist()
    n = len(c)
    last = n - 1

    gap_top = [math.nan] * n
    for t in range(2, n):
        if l[t - 2] - h[t] >= GAP_ATR * atr[t]:
            gap_top[t] = l[t - 2]

    lows: list[list] = []                 # two latest pivot lows: [price, still active]
    highs: list[tuple[int, float]] = []   # two latest pivot highs: (bar, price)
    session_low = math.inf
    prev_low = math.nan
    prev_active = False
    setup = False
    sweep_low = 0.0
    start = 0
    inverted = False
    broke_line = False
    trades: list[tuple[float, float, float]] = []  # (stop, target, size)
    event = False

    for i in range(n):
        if i > 0 and new_session[i]:
            prev_low = session_low
            prev_active = True
            session_low = math.inf

        # Exits of trades opened on earlier bars.
        if trades:
            still_open = [tr for tr in trades if not (l[i] <= tr[0] or h[i] >= tr[1])]
            if i == last and len(still_open) < len(trades):
                event = True
            trades = still_open

        p = i - PIVOT_BARS
        if p >= 0 and pivot_high[p]:
            highs = highs[-1:] + [(p, h[p])]

        if setup and (c[i] < sweep_low or i - start > MAX_SETUP_BARS):
            setup = False

        # Sweep of a level known before this bar.
        swept = bool(lows) and lows[-1][1] and l[i] < lows[-1][0] < c[i]
        if len(lows) == 2 and abs(lows[1][0] - lows[0][0]) <= EQUAL_ATR * atr[i]:
            level, active = min(lows)
            if active and l[i] < level < c[i]:
                swept = True
        if prev_active and l[i] < prev_low < c[i]:
            swept = True

        # Remove every level this bar traded through, then add a new pivot low.
        for entry_level in lows:
            if l[i] < entry_level[0]:
                entry_level[1] = False
        if prev_active and l[i] < prev_low:
            prev_active = False
        session_low = min(session_low, l[i])
        if p >= 0 and pivot_low[p]:
            lows = lows[-1:] + [[l[p], True]]

        if swept and (not setup or l[i] < sweep_low):
            setup = True
            sweep_low = l[i]
            start = i
            inverted = False
            broke_line = False
        if not setup or i == 0:
            continue

        if not inverted:
            first_gap = max(start - GAP_LOOKBACK, 0)
            inverted = any(c[i - 1] <= gap_top[t] < c[i] for t in range(first_gap, i + 1))
        if not broke_line and len(highs) == 2 and highs[1][1] < highs[0][1]:
            (x1, y1), (x2, y2) = highs
            slope = (y2 - y1) / (x2 - x1)
            broke_line = c[i] > y2 + slope * (i - x2) and c[i - 1] <= y2 + slope * (i - 1 - x2)

        if inverted and broke_line:
            setup = False
            if in_killzone[i] and countable[i]:
                entry = c[i]
                stop = sweep_low - STOP_ATR * atr[i]
                risk = entry - stop
                if risk > 0.0 and entry != 0.0:
                    size = RISK_PER_TRADE / (risk / abs(entry))
                    trades.append((stop, entry + REWARD_RISK * risk, size))
                    if i == last:
                        event = True

    return sum(tr[2] for tr in trades), event


def _replay(bars: pd.DataFrame) -> tuple[float, bool]:
    """Target weight of one ETF and whether a trade opened or closed on the last bar."""
    index = bars.index
    high = bars["high"].to_numpy(dtype=float)
    low = bars["low"].to_numpy(dtype=float)
    close = bars["close"].to_numpy(dtype=float)
    atr = _wilder_atr(high, low, close)

    days = index.normalize()
    new_session = [False] + (days[1:] != days[:-1]).tolist()
    end_minute = np.asarray(index.hour) * 60 + np.asarray(index.minute)
    in_killzone = ((end_minute >= KILLZONE_FIRST_END) & (end_minute <= KILLZONE_LAST_END)).tolist()
    countable = ((np.arange(len(index)) >= WARMUP_BARS) & (np.asarray(index.year) >= START_YEAR)).tolist()

    long_size, long_event = _replay_longs(high, low, close, atr, new_session, in_killzone, countable)
    short_size, short_event = _replay_longs(-low, -high, -close, atr, new_session, in_killzone, countable)
    weight = max(-CAP, min(CAP, long_size - short_size))
    return float(weight), long_event or short_event


class Strategy(BaseStrategy):
    universe = ["GLD", "TLT", "USO"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["high", "low", "close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = prices.index[-1]
        changed: dict[str, float] = {}
        for ticker in self.universe:
            bars = pd.DataFrame({name: prices[name][ticker] for name in self.fields}).dropna()
            if len(bars) <= WARMUP_BARS or bars.index[-1] != now:
                continue
            weight, event = _replay(bars)
            if event:
                changed[ticker] = weight

        if not changed:
            return None

        target: dict[str, float | None] = {t: changed.get(t) for t in self.universe}
        gross = sum(
            abs(changed[t]) if t in changed else abs(ctx.holdings.get(t, 0.0))
            for t in self.universe
        )
        if gross > MAX_GROSS:
            for t in self.universe:
                held = float(ctx.holdings.get(t, 0.0))
                if t not in changed and abs(held) > CAP:
                    target[t] = math.copysign(CAP, held)
        return target
