"""All-Time-High Trend on S&P 500 Stocks with ATR Trailing Stop.

Paper: Rane, S. (2026), "Legends Versus the Index: A Preregistered Backtest of
Famous Traders' Published Rules", Zenodo. doi:10.5281/zenodo.24966072

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (daily closes only).
   Long only, no shorts, no leverage.
2. Slots: at most 40 positions, each sized at 2.5% of NAV (1/40). Unfilled
   slots stay in cash, which earns nothing.
3. Entry signal: a stock whose close today is at least the maximum of its
   closes over the last 252 sessions (including today) is a candidate,
   provided it is not already held and its close is at least $10.
4. If candidates exceed the free slots, fill the free slots with the
   candidates having the smallest 20-day ATR as a fraction of price (ties
   broken by ticker). Do not exceed 40 positions.
5. ATR proxy: because only closes are available, ATR(20) = the mean of the
   absolute daily close-to-close changes over the last 20 sessions (in price
   units).
6. Exit: track each position's highest close since entry. Sell the position
   when the close is at or below (highest close minus 12 times the current
   ATR(20) proxy). Evaluate this daily.
7. Also exit a position if the stock leaves the S&P 500 membership data
   (delisting or removal), at the last available price.
8. Hold the position unchanged on all days without an exit; weights of held
   positions stay at 2.5% of NAV at entry and are not rebalanced (they drift
   with price). Return 'no change' for held names.
9. Expected to hold fewer than 40 names, and mostly less than fully invested,
   in weak markets.

Implementation notes
* No state is kept on ``self`` (the engine forbids it). Positions come from
  ``ctx.holdings``; the highest close since entry is the maximum close in
  ``prices`` from ``ctx.entry_date`` (the session the position opened)
  onward. A position older than the 500-session window uses the highest close
  in the window instead (an approximation forced by the lookback limit).
* A stock needs 252 priced closes (the full 252-session window) to be a
  candidate; with fewer it gives no signal.
* The stop is close-based: it is checked on daily closes and the sale fills at
  the next session's close. A held stock whose ATR cannot be computed is kept.
* Rule 7 is done by the engine: a held stock that leaves the index is sold at
  the next decision, and a delisted one is closed at its last price. Such
  stocks are not in ``prices`` and are not counted as occupying a slot.
* "No leverage" (rule 1): held positions drift, so new 2.5% slots are only
  opened while the held weights (after today's exits) plus the new slots stay
  at or below 100% of NAV.
* Returns ``None`` on days with no entry and no exit; otherwise held names get
  ``None`` (kept, not rebalanced), exits get 0 and entries get 1/40.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_SLOTS = 40
SLOT_WEIGHT = 1.0 / MAX_SLOTS
HIGH_WINDOW = 252
ATR_WINDOW = 20
ATR_MULT = 12.0
MIN_PRICE = 10.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        close = prices.iloc[-1]
        atr = prices.diff().abs().iloc[-ATR_WINDOW:].mean()
        columns = set(prices.columns)

        # Exits: trailing stop on held names still in the index.
        held = [t for t in ctx.holdings if t in columns]
        exits: list[str] = []
        kept: list[str] = []
        for t in held:
            c = close[t]
            a = atr[t]
            entered = ctx.entry_date.get(t)
            series = prices[t] if entered is None else prices.loc[prices.index >= entered, t]
            highest = series.max()
            if (np.isfinite(c) and np.isfinite(a) and np.isfinite(highest)
                    and c <= highest - ATR_MULT * a):
                exits.append(t)
            else:
                kept.append(t)

        # Entries: 252-session high, price floor, not already held.
        window = prices.iloc[-HIGH_WINDOW:]
        full = window.notna().all() & (len(window) >= HIGH_WINDOW)
        is_high = close >= window.max()
        ok = full & is_high & (close >= MIN_PRICE) & (atr > 0) & np.isfinite(atr)
        held_set = set(ctx.holdings)
        candidates = [t for t in prices.columns[ok.to_numpy()] if t not in held_set]

        free_slots = MAX_SLOTS - len(kept)
        invested = sum(float(ctx.holdings[t]) for t in kept)
        cash_slots = int(math.floor((1.0 - invested) / SLOT_WEIGHT + 1e-9))
        n_new = max(0, min(free_slots, cash_slots, len(candidates)))

        new: list[str] = []
        if n_new > 0:
            ranks = pd.DataFrame({
                "ticker": candidates,
                "ratio": [float(atr[t] / close[t]) for t in candidates],
            }).sort_values(["ratio", "ticker"], kind="mergesort")
            new = list(ranks["ticker"].iloc[:n_new])

        if not exits and not new:
            return None

        out: dict[str, float | None] = {t: None for t in kept}
        for t in exits:
            out[t] = 0.0
        for t in new:
            out[t] = float(SLOT_WEIGHT)
        return out
