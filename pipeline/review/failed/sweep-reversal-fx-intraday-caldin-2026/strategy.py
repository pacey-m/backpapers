"""Liquidity sweep reversal on G10 FX (intraday, 60-minute bars).

Paper: Caldin, A. S. (2026), "LAB #5488 NEUTRAL: TG AUTO: CHAMPION PIPELINE v2
#5487: FAILS_BENCH ... E8 Intelligence Research", Zenodo.
doi:10.5281/zenodo.24361122

Rules (meta.json "rules"):
1. Use 60-minute bars. The session runs 17:00 to 17:00 New York time; all times
   below are New York clock times.
2. Reference range for each pair: the highest high and lowest low of the bars
   from 17:00 (previous evening) to 02:00 on the current day.
3. Decision at 09:00. Look at the bars from 02:00 to 09:00 and the 09:00
   decision price (the close of the last completed bar).
4. Short sweep: if the maximum high in the 02:00-09:00 window exceeds the range
   high AND the decision price is below the range high, go short this pair with
   weight -0.25.
5. Long sweep: if the minimum low in the 02:00-09:00 window is below the range
   low AND the decision price is above the range low, go long with weight +0.25.
6. If both conditions are true, or neither is, stay flat in that pair.
7. Stop: at each later decision time, close the position if the price has moved
   beyond the swept extreme (above the swept high for shorts, below the swept
   low for longs).
8. Exit at the 16:00 decision, setting all weights to 0. No overnight
   positions. Pairs are handled independently; maximum gross exposure is 0.75.

Implementation notes
* Bars are indexed by their END time. The range window is the bars ending after
  17:00 the previous evening and at or before 02:00 (built across midnight from
  the previous evening's bars); the sweep window is the bars ending after 02:00
  and at or before 09:00. The decision price is the close of the last completed
  bar (the bar ending 09:00 at the 09:00 decision).
* "Swept extreme" is read as the extreme reached during the sweep: the maximum
  high of the 02:00-09:00 window for shorts and its minimum low for longs.
* Decision times are 09:00 (entry), 12:00 (stop check) and 16:00 (exit). The
  rules fix only 09:00 and 16:00; the stop applies "at each later decision
  time", so a single midday stop check is used (hourly checks made validation
  too slow). The stop is close-based: the close of the latest completed
  60-minute bar is compared with the swept extreme. A stopped pair is not
  re-entered that day; entries happen only at 09:00.
* If the range or sweep bars are missing (or NaN) for a pair, that pair stays
  flat. When nothing changes the method returns None.
* lookback = 24 bars covers 17:00 the previous evening to 12:00.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = ["EUR_USD", "GBP_USD", "USD_JPY"]
WEIGHT = 0.25
ENTRY_HOUR = 9
EXIT_HOUR = 16
RANGE_START = pd.Timedelta(hours=-7)   # 17:00 the previous evening
RANGE_END = pd.Timedelta(hours=2)      # 02:00
SWEEP_END = pd.Timedelta(hours=9)      # 09:00


class Strategy(BaseStrategy):
    universe = PAIRS
    rebalance = "I"
    lookback = 24
    decision_times = ["09:00", "12:00", "16:00"]
    bar = "60Min"
    fields = ["high", "low", "close"]

    def _levels(self, prices: pd.DataFrame, t: pd.Timestamp):
        """Arrays (range_high, range_low, sweep_high, sweep_low, price) per pair, or None."""
        day = t.normalize()
        idx = prices.index
        in_range = (idx > day + RANGE_START) & (idx <= day + RANGE_END)
        in_sweep = (idx > day + RANGE_END) & (idx <= day + SWEEP_END)
        done = idx <= t
        if not in_range.any() or not in_sweep.any() or not done.any():
            return None
        last_pos = int(np.flatnonzero(done)[-1])
        if idx[last_pos] <= day + RANGE_END:
            return None
        high = prices["high"][PAIRS].to_numpy(dtype=float)
        low = prices["low"][PAIRS].to_numpy(dtype=float)
        close = prices["close"][PAIRS].to_numpy(dtype=float)
        return (
            high[in_range].max(axis=0),
            low[in_range].min(axis=0),
            high[in_sweep].max(axis=0),
            low[in_sweep].min(axis=0),
            close[last_pos],
        )

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        t = ctx.time
        if t is None:
            return None
        hour = t.hour

        if hour >= EXIT_HOUR:
            if not ctx.holdings:
                return None
            return {p: 0.0 for p in PAIRS}

        if hour == ENTRY_HOUR and t.minute == 0:
            out: dict[str, float | None] = {p: 0.0 for p in PAIRS}
            lv = self._levels(prices, t)
            if lv is None:
                return out
            range_high, range_low, sweep_high, sweep_low, price = lv
            for i, p in enumerate(PAIRS):
                vals = (range_high[i], range_low[i], sweep_high[i], sweep_low[i], price[i])
                if not all(np.isfinite(v) for v in vals):
                    continue
                short = sweep_high[i] > range_high[i] and price[i] < range_high[i]
                long = sweep_low[i] < range_low[i] and price[i] > range_low[i]
                if short and not long:
                    out[p] = -WEIGHT
                elif long and not short:
                    out[p] = WEIGHT
            return out

        # Later decision times: close-based stop on held pairs only.
        held = {p: w for p, w in ctx.holdings.items() if p in PAIRS and w != 0}
        if not held:
            return None
        lv = self._levels(prices, t)
        if lv is None:
            return None
        _, _, sweep_high, sweep_low, price = lv
        exits: dict[str, float] = {}
        for i, p in enumerate(PAIRS):
            w = held.get(p)
            if w is None or not np.isfinite(price[i]):
                continue
            if w < 0 and np.isfinite(sweep_high[i]) and price[i] > sweep_high[i]:
                exits[p] = 0.0
            elif w > 0 and np.isfinite(sweep_low[i]) and price[i] < sweep_low[i]:
                exits[p] = 0.0
        if not exits:
            return None
        return {p: exits.get(p) for p in PAIRS}
