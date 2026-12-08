"""Cutler RSI(2) pullback inside an uptrend (S&P 500 stocks).

Paper: Walton, T. (2026), "Daily RSI(2) Pullback Inside an Uptrend (Cutler
RSI): A Reproduced Research Note", Zenodo. doi:10.5281/zenodo.24236031

Rules (meta.json "rules"):
1. Universe: on each daily decision date, the stocks that are S&P 500 members
   on that date and have at least 201 valid closes in the window.
2. Cutler RSI(2): take the last 2 daily close-to-close changes; avg_gain = mean
   of max(change, 0); avg_loss = mean of max(-change, 0);
   RSI = 100 - 100/(1 + avg_gain/avg_loss). If avg_loss = 0, RSI = 100
   (RSI = 50 if both averages are 0).
3. Uptrend filter: today's close > 200-session simple moving average of
   closes, AND the 50-session SMA > the 200-session SMA.
4. Entry signal: the stock passes the uptrend filter and its Cutler RSI(2) is
   below 10 at today's close.
5. Exit: close a held position when its Cutler RSI(2) at today's close is
   above 70, or when it has been held for 10 sessions (counted from the entry
   date), whichever comes first. Also close it if the stock is no longer in
   the index universe.
6. Sizing: each position gets a target weight of 0.10 of NAV, with at most 10
   positions at once, so gross exposure is at most 1.0 and there is no
   leverage. Positions are not resized while held; the 0.10 target applies
   only at entry.
7. If there are more entry candidates than free slots, fill the slots with the
   candidates that have the lowest RSI(2), breaking ties by ticker
   alphabetically. Stocks already held are not re-entered.
8. Unused capital stays in cash, which earns nothing. On days with no entry
   and no exit, return no change.

Implementation notes
* Indicators use each stock's own non-NaN closes: every column is compacted
  so its valid closes sit at the bottom in date order, then the last 200 / 50
  valid closes give the SMAs and the last 3 give the two changes for RSI(2).
* Exits are processed first; the slots they free are filled the same day.
* Holding time is ctx.sessions_held (sessions since the entry session); the
  position is closed once it reaches 10 or more. Exits are close-based.
* Kept positions are returned as None so they keep their drifted weight.
* A held stock that left the index is not in today's columns, so it cannot be
  named; the engine sells it at this decision automatically. It does not count
  towards the 10 slots, and its sale alone counts as an exit (no "no change").
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_CLOSES = 201
SMA_LONG = 200
SMA_SHORT = 50
RSI_ENTRY = 10.0
RSI_EXIT = 70.0
MAX_HOLD = 10
SLOT_WEIGHT = 0.10
MAX_POSITIONS = 10


def _cutler_rsi2(last3: np.ndarray) -> np.ndarray:
    """Cutler RSI(2) per column from the last 3 valid closes (rows)."""
    changes = np.diff(last3, axis=0)
    gain = np.maximum(changes, 0.0).mean(axis=0)
    loss = np.maximum(-changes, 0.0).mean(axis=0)
    rsi = np.full(gain.shape, 100.0)
    pos = loss > 0
    rsi[pos] = 100.0 - 100.0 / (1.0 + gain[pos] / loss[pos])
    rsi[(loss == 0) & (gain == 0)] = 50.0
    rsi[np.isnan(gain) | np.isnan(loss)] = np.nan
    return rsi


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 252

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        tickers = list(prices.columns)
        arr = prices.to_numpy(dtype=float, copy=True)
        valid = ~np.isnan(arr)
        counts = valid.sum(axis=0)
        # Move NaNs to the top of each column, keeping valid closes in date order.
        order = np.argsort(valid, axis=0, kind="stable")
        packed = np.take_along_axis(arr, order, axis=0)

        rsi = _cutler_rsi2(packed[-3:]) if len(packed) >= 3 else np.full(len(tickers), np.nan)
        rsi[counts < 3] = np.nan

        sma_long = packed[-SMA_LONG:].mean(axis=0)
        sma_short = packed[-SMA_SHORT:].mean(axis=0)
        close = packed[-1]
        eligible = counts >= MIN_CLOSES
        uptrend = eligible & (close > sma_long) & (sma_short > sma_long)

        rsi_of = dict(zip(tickers, rsi))
        col_set = set(tickers)
        held = [t for t, w in ctx.holdings.items() if w != 0.0]
        dropped = [t for t in held if t not in col_set]  # sold by the engine

        out: dict[str, float | None] = {}
        kept: list[str] = []
        exits = 0
        for t in held:
            if t not in col_set:
                continue
            r = rsi_of.get(t, np.nan)
            if (not np.isnan(r) and r > RSI_EXIT) or ctx.sessions_held(t, prices) >= MAX_HOLD:
                out[t] = 0.0
                exits += 1
            else:
                out[t] = None
                kept.append(t)

        held_set = set(held)
        candidates = sorted(
            (float(r), t)
            for t, r, ok in zip(tickers, rsi, uptrend)
            if ok and t not in held_set and not np.isnan(r) and r < RSI_ENTRY
        )
        free = max(MAX_POSITIONS - len(kept), 0)
        entries = [t for _, t in candidates[:free]]
        for t in entries:
            out[t] = SLOT_WEIGHT

        if exits == 0 and not entries and not dropped:
            return None
        return out
