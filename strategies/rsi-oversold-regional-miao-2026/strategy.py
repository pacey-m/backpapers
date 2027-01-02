"""RSI(14) oversold bounce on US, China, Hong Kong and European equity ETFs.

Paper: Miao, X. (2026), "Accessibility-Driven Consensus in Trading Signals: A
Strict Intersection Approach from Global Financial Apps", Modern Economics &
Management Forum 7(6), 498-500. doi:10.32629/memf.v7i6.5722

Rules (meta.json "rules"):
1. The portfolio has four equal slices of 25%, one each for SPY, ASHR, EWH and
   VGK (tickers and equal slices are our choice; the paper names only the four
   regions). Each slice is treated independently.
2. At each daily close, compute each ETF's 14-day RSI from daily adjusted
   closes. Daily gain = max(close change, 0) and daily loss = max(minus the
   close change, 0). The first average gain and loss are the simple means of the
   first 14 changes, and each later average is (previous average x 13 + today's
   value) / 14, run over all history available (Wilder smoothing is our choice).
   RSI = 100 - 100 / (1 + average gain / average loss). It is 100 if the average
   loss is zero, and 50 if both averages are zero.
3. Entry: if an ETF's slice is in cash and its RSI is strictly below 30, buy it
   with a target weight of +25%.
4. Exit: if an ETF's slice is held and its RSI is strictly above 50, sell it and
   leave that 25% in cash. While the RSI is between the thresholds the slice
   keeps its current state. There is no stop-loss, time limit or short position.
5. Decide every NYSE session and trade at the next session's close (our choice).
   Return new target weights only when some slice enters or exits (+25% for
   every held slice, 0 for the others); otherwise return no change. Unused
   capital stays in cash. Each slice is expected to be in cash most of the time,
   well over a third of it (our expectation).

Implementation notes
* expanding = True, so the RSI is run over each ETF's full non-missing close
  history up to the decision date.
* A slice is held if its weight in ctx.holdings is positive. Earlier signals are
  not replayed: at the first decision all slices are flat.
* An ETF with no close on the decision date, or fewer than 15 closes, keeps its
  slice's current state.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_DAYS = 14
ENTRY_BELOW = 30.0
EXIT_ABOVE = 50.0
SLICE = 0.25


def _wilder_average(values: np.ndarray) -> float:
    """Wilder average: mean of the first 14 values, then (prev x 13 + value) / 14."""
    seeded = np.concatenate(([values[:RSI_DAYS].mean()], values[RSI_DAYS:]))
    return float(pd.Series(seeded).ewm(alpha=1.0 / RSI_DAYS, adjust=False).mean().iloc[-1])


def _rsi(closes: np.ndarray) -> float:
    """RSI at the last close; needs at least RSI_DAYS + 1 closes."""
    changes = np.diff(closes)
    avg_gain = _wilder_average(np.maximum(changes, 0.0))
    avg_loss = _wilder_average(np.maximum(-changes, 0.0))
    if avg_loss == 0.0:
        return 50.0 if avg_gain == 0.0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ["SPY", "ASHR", "EWH", "VGK"]
    rebalance = "D"
    lookback = RSI_DAYS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = {t: ctx.holdings.get(t, 0.0) > 0.0 for t in self.universe}
        changed = False
        for ticker in self.universe:
            series = prices[ticker]
            closes = series.dropna().to_numpy(dtype=float)
            if pd.isna(series.iloc[-1]) or len(closes) < RSI_DAYS + 1:
                continue
            rsi = _rsi(closes)
            if not held[ticker] and rsi < ENTRY_BELOW:
                held[ticker] = True
                changed = True
            elif held[ticker] and rsi > EXIT_ABOVE:
                held[ticker] = False
                changed = True
        if not changed:
            return None
        return {t: (SLICE if held[t] else 0.0) for t in self.universe}
