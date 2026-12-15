"""Liquidity-sweep pullback continuation (GBP/USD, 30-minute bars).

Paper: Caldin, A. S. (2026), "CHAMPION PIPELINE v2 #5460: FAILS_BENCH - TG AUTO:
CHAMPION PIPELINE v2 #5458: IMPROVES - TG AUTO: CHAMPION PIPELINE v2 #5 - E8
Intelligence Research", Zenodo. doi:10.5281/zenodo.24300553

Rules (meta.json "rules"):
1. Use 30-minute GBP_USD bars. Decisions are made at each 30-minute bar close
   from 03:00 to 16:30 New York time; orders fill one minute later.
2. Bullish sweep: a bar whose low is below the lowest low of the previous 20
   bars and whose close is above that 20-bar low. Record the sweep bar's low as
   the stop level and its midpoint (high+low)/2 as the pullback level. Bearish
   sweep is the mirror image (high above the previous 20-bar high, close back
   below it).
3. After a bullish sweep, a setup stays valid for 6 bars. Enter long at the
   first decision where the bar close is at or below the pullback level but
   still above the sweep low. Bearish setups enter short symmetrically. Only
   one setup is active at a time; a new sweep replaces an unfilled one.
4. Risk distance R = |entry close - sweep extreme|. Exit at a decision when the
   close reaches entry +/- 2R (target) or crosses the sweep extreme (stop,
   checked on closes only).
5. Exit after 24 bars (12 hours) if neither level is hit. Also exit at the
   'close-1' decision (one minute before 17:00 New York) so nothing is held
   overnight, and do not enter after 16:30.
6. Position size: risk 0.25% of NAV per trade, so weight = 0.0025 / (R / entry
   price). Cap the weight at 1.0 notional and keep it flat otherwise.

Implementation notes
* No state is kept between calls. The pending setup is rebuilt from the bars
  each time: the active setup at bar i is the most recent sweep among the 6
  bars before i (a newer sweep replaces an older one). A setup is used only at
  the first decision bar after its sweep where the pullback condition holds;
  if that bar has passed, the setup is spent.
* The open position comes from ctx.holdings. Its entry bar is the last bar
  ending at or before ctx.entry_date; the setup active at that bar gives the
  sweep extreme (stop) and R = |entry-bar close - stop|. If it cannot be
  rebuilt (outside the window, direction mismatch), the position is closed.
* Sweeps are detected on every 30-minute bar, overnight bars included, and the
  20-bar lookback excludes the sweep bar. Bars with zero range are skipped. A
  bar that sweeps both the high and the low is ambiguous and is not counted as
  a sweep. The sweep bar itself cannot be the entry bar.
* "Crosses the stop" means the close is strictly beyond the sweep extreme; the
  target is hit when the close reaches entry +/- 2R. All checks use bar closes.
* Bars held counts 30-minute bars after the entry bar; exit at 24 or more.
* The sizing uses the entry-bar close as the entry price.
* lookback = 56 bars: a held position is at most 23 bars old (older ones are
  exited), its setup at most 6 bars older still, and that sweep needs 20 bars
  before it (50 bars), so 56 bars give the same results as a longer window.
  For speed, sweeps are evaluated only on the few bars that matter, and the
  prices are converted to numpy once per call.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GBP_USD"
SWEEP_LOOKBACK = 20
SETUP_BARS = 6
TARGET_R = 2.0
MAX_BARS_HELD = 24
RISK_PER_TRADE = 0.0025
MAX_WEIGHT = 1.0
FIRST_DECISION_MIN = 3 * 60        # 03:00
LAST_ENTRY_MIN = 16 * 60 + 30      # 16:30

DECISION_TIMES = [
    f"{m // 60:02d}:{m % 60:02d}"
    for m in range(FIRST_DECISION_MIN, LAST_ENTRY_MIN + 1, 30)
] + ["close-1"]


class Strategy(BaseStrategy):
    universe = ["GBP_USD"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "30Min"
    fields = ["high", "low", "close"]
    lookback = 56

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = float(ctx.holdings.get(TICKER, 0.0))
        flat_out = {TICKER: 0.0} if held != 0.0 else None

        now = ctx.time
        if now is None:
            return flat_out
        now_min = now.hour * 60 + now.minute
        if now_min > LAST_ENTRY_MIN or now_min < FIRST_DECISION_MIN:
            return flat_out  # close-1: flat overnight, no entries

        cols = prices.columns
        vals = prices.to_numpy(dtype=float)
        high = vals[:, cols.get_loc(("high", TICKER))]
        low = vals[:, cols.get_loc(("low", TICKER))]
        close = vals[:, cols.get_loc(("close", TICKER))]
        idx = prices.index
        ok = np.isfinite(high) & np.isfinite(low) & np.isfinite(close)
        if not ok.all():
            high, low, close, idx = high[ok], low[ok], close[ok], idx[ok]
        n = len(close)
        if n < SWEEP_LOOKBACK + 2:
            return flat_out

        tod = np.asarray(idx.hour) * 60 + np.asarray(idx.minute)
        is_decision = (tod >= FIRST_DECISION_MIN) & (tod <= LAST_ENTRY_MIN) & (tod % 30 == 0)

        def sweep_at(j: int) -> int:
            """Sweep direction of bar j: +1 bullish, -1 bearish, 0 none."""
            if j < SWEEP_LOOKBACK:
                return 0
            h, l, c = high[j], low[j], close[j]
            if not h > l:
                return 0
            win_low = low[j - SWEEP_LOOKBACK:j].min()
            win_high = high[j - SWEEP_LOOKBACK:j].max()
            bull = l < win_low and c > win_low
            bear = h > win_high and c < win_high
            if bull and not bear:
                return 1
            if bear and not bull:
                return -1
            return 0

        def in_zone(direction: int, stop: float, pull: float, c: float) -> bool:
            if direction > 0:
                return stop < c <= pull
            return pull <= c < stop

        def setup_at(i: int) -> tuple[int, float, float] | None:
            """Active, unspent setup at bar i: (direction, stop, pullback)."""
            for j in range(i - 1, max(i - SETUP_BARS, 0) - 1, -1):
                d = sweep_at(j)
                if d == 0:
                    continue
                stop = float(low[j] if d > 0 else high[j])
                pull = float((high[j] + low[j]) / 2.0)
                for k in range(j + 1, i):
                    if is_decision[k] and in_zone(d, stop, pull, float(close[k])):
                        return None  # setup already triggered earlier
                return d, stop, pull
            return None

        if held != 0.0:
            entered = ctx.entry_date.get(TICKER)
            if entered is None:
                return {TICKER: 0.0}
            e = int(idx.searchsorted(entered, side="right")) - 1
            if e < 0 or (n - 1 - e) >= MAX_BARS_HELD:
                return {TICKER: 0.0}
            setup = setup_at(e)
            if setup is None or setup[0] != (1 if held > 0 else -1):
                return {TICKER: 0.0}
            direction, stop, _ = setup
            entry_close = float(close[e])
            risk = abs(entry_close - stop)
            if risk <= 0.0:
                return {TICKER: 0.0}
            c = float(close[-1])
            if direction > 0:
                hit = c >= entry_close + TARGET_R * risk or c < stop
            else:
                hit = c <= entry_close - TARGET_R * risk or c > stop
            return {TICKER: 0.0} if hit else None

        i = n - 1
        if not is_decision[i]:
            return None
        setup = setup_at(i)
        if setup is None:
            return None
        direction, stop, pull = setup
        c = float(close[i])
        if not in_zone(direction, stop, pull, c):
            return None
        risk = abs(c - stop)
        if risk <= 0.0 or c <= 0.0:
            return None
        size = min(RISK_PER_TRADE / (risk / c), MAX_WEIGHT)
        if not np.isfinite(size) or size <= 0.0:
            return None
        return {TICKER: float(direction * size)}
