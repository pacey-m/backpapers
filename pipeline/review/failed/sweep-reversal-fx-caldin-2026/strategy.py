"""Liquidity sweep reversal on G10 FX hourly bars.

Paper: Caldin, A. S. (2026), "LAB #5486 NEUTRAL: TG AUTO: CHAMPION PIPELINE v2
#5485: FAILS_BENCH ... E8 Intelligence Research", Zenodo.
doi:10.5281/zenodo.24361017

Rules (meta.json "rules"):
1. Use 60-minute bars for each pair. Decision times are every full hour from
   02:00 to 15:00 New York time.
2. At each decision, take the last completed bar. Compute H = highest high and
   L = lowest low of the 24 bars before it.
3. Short signal: the last bar's high is above H and its close is below H. Long
   signal: its low is below L and its close is above L. If both occur, do
   nothing.
4. On a short signal with no open position in that pair, go short at weight
   -0.3. On a long signal, go long at +0.3. Orders fill one minute after the
   decision.
5. Exit at the first decision where either condition holds. (a) The position
   is 8 bars old. (b) A stop is hit: the last close is beyond the sweep
   extreme, i.e. above the sweep bar's high for a short or below its low for a
   long. Flat positions stay flat.
6. Close all positions at the 16:00 decision so nothing is held overnight.
   Each pair is handled independently. Gross exposure is at most 0.9.

Implementation notes
* No state is kept. The sweep bar is recovered from ctx.entry_date: the entry
  fills one minute after the decision, so the sweep bar is the last bar whose
  end time is before the entry time. Its high/low is the stop level.
* Position age = completed 60-minute bars since entry (as ctx.sessions_held
  counts them); the position exits at the first decision where it is >= 8 bars.
* The stop is checked on the close of the last completed hourly bar at each
  decision (a close-based stop), not intrabar.
* A pair that is exited at a decision is not re-entered at that same decision
  (the "no open position" condition is judged on the position held at the
  decision). An open position ignores new signals.
* At 16:00 every held pair is closed; no new entries are made then.
* Signals need non-missing high, low and close for the 25 bars; otherwise no
  entry. If the sweep bar has left the window, only the age exit applies.
* lookback = 30 bars: 25 for the signal, and a position is at most ~9 bars
  past its sweep bar, so the stop level is always in the window. The data are
  converted to numpy arrays once per call to keep each call fast.
* Gross exposure is at most 3 x 0.3 = 0.9 by construction.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RANGE_BARS = 24
MAX_AGE_BARS = 8
SIZE = 0.3
FLAT_HOUR = 16


class Strategy(BaseStrategy):
    universe = ["GBP_USD", "EUR_JPY", "AUD_USD"]
    rebalance = "I"
    decision_times = [f"{h:02d}:00" for h in range(2, 17)]
    bar = "60Min"
    fields = ["high", "low", "close"]
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        t = ctx.time
        if t is not None and t.hour == FLAT_HOUR and t.minute == 0:
            held = [p for p in self.universe if ctx.holdings.get(p, 0.0) != 0.0]
            return {p: 0.0 for p in held} if held else None

        n = len(prices)
        if n == 0:
            return None
        highs = prices["high"][self.universe].to_numpy(dtype=float)
        lows = prices["low"][self.universe].to_numpy(dtype=float)
        closes = prices["close"][self.universe].to_numpy(dtype=float)
        index = prices.index

        out: dict[str, float | None] = {}
        for j, pair in enumerate(self.universe):
            pos = float(ctx.holdings.get(pair, 0.0))
            if pos != 0.0:
                out[pair] = self._exit(pair, pos, highs[:, j], lows[:, j], closes[:, j], index, ctx)
            else:
                out[pair] = self._entry(highs[:, j], lows[:, j], closes[:, j])

        if all(v is None for v in out.values()):
            return None
        return out

    @staticmethod
    def _entry(high: np.ndarray, low: np.ndarray, close: np.ndarray) -> float | None:
        if len(close) < RANGE_BARS + 1:
            return None
        h_win = high[-RANGE_BARS - 1:-1]
        l_win = low[-RANGE_BARS - 1:-1]
        if not (np.isfinite(h_win).all() and np.isfinite(l_win).all()):
            return None
        hh = float(h_win.max())
        ll = float(l_win.min())
        bh, bl, bc = float(high[-1]), float(low[-1]), float(close[-1])
        if not (np.isfinite(bh) and np.isfinite(bl) and np.isfinite(bc)):
            return None
        short_sig = bh > hh and bc < hh
        long_sig = bl < ll and bc > ll
        if short_sig and long_sig:
            return None
        if short_sig:
            return -SIZE
        if long_sig:
            return SIZE
        return None

    @staticmethod
    def _exit(pair: str, pos: float, high: np.ndarray, low: np.ndarray,
              close: np.ndarray, index: pd.DatetimeIndex, ctx: Context) -> float | None:
        entered = ctx.entry_date.get(pair)
        if entered is None:
            return None
        n_before = int(index.searchsorted(entered, side="left"))
        n_after = len(index) - int(index.searchsorted(entered, side="right"))
        if n_after >= MAX_AGE_BARS:
            return 0.0
        last_close = float(close[-1])
        if n_before == 0 or not np.isfinite(last_close):
            return None
        sweep_high = float(high[n_before - 1])
        sweep_low = float(low[n_before - 1])
        if pos < 0.0 and np.isfinite(sweep_high) and last_close > sweep_high:
            return 0.0
        if pos > 0.0 and np.isfinite(sweep_low) and last_close < sweep_low:
            return 0.0
        return None
