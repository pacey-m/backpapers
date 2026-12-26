"""High-volatility relief trade: stocks and high yield versus Treasuries.

Paper: Di Bonaventura, L. and Morini, R. (2024), "How Do Macro-Financial Factors
Influence Asset Classes' Performance? An Empirical Analysis", Research Square.
doi:10.21203/rs.3.rs-5431562/v1

Rules (meta.json "rules"):
1. Decisions are made at the close of the last session of each month. For ^VIX
   and ^MOVE separately, take the month-end closes (the last available close in
   each calendar month, the current one being the decision date's) for the most
   recent 33 month-ends, or all available month-ends if there are fewer, with a
   minimum of 24. With fewer than 24, stay in cash.
2. Use only months in which both indices have a value. Standardise each index
   over this window (subtract its window mean and divide by its window sample
   standard deviation). The composite for each month is the simple average of
   the two z-scores.
3. Over the composite values in the same window, including the current month,
   compute the 75th percentile and the median (linear interpolation).
4. Entry, when not in the trade: if the current composite is above the 75th
   percentile and is lower than the previous month-end's composite (both taken
   from the same standardised window), set SPY +50%, HYG +50% and IEF -50% of
   NAV.
5. Holding, when in the trade: if the current composite is still above the
   median, leave the positions unchanged (no rebalancing), even if volatility
   rises again.
6. Exit, when in the trade: if the current composite is at or below the median,
   close all three positions.
7. When not in the trade and the entry condition is not met, hold nothing (all
   cash). ^VIX and ^MOVE always have zero weight.

Implementation notes
* Month-end values are the last non-missing close of each index in each calendar
  month of the window. Months missing either index are dropped, then the last 33
  are kept. (The engine's one forced initial decision is not a month-end; there
  the latest close stands in for the current month-end close.)
* "In the trade" means a non-zero SPY position is currently held.
* No signal (stay flat if flat, hold if in the trade) when either standard
  deviation is zero or not finite, or when the current month has no value for
  one of the indices, so there is no current composite.
* lookback = 700 sessions, about 33 calendar months.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNALS = ["^VIX", "^MOVE"]
MAX_MONTHS = 33
MIN_MONTHS = 24
ENTRY_QUANTILE = 0.75
EXIT_QUANTILE = 0.50
TRADE = {"SPY": 0.5, "HYG": 0.5, "IEF": -0.5}
FLAT = {"SPY": 0.0, "HYG": 0.0, "IEF": 0.0}


class Strategy(BaseStrategy):
    universe = ["SPY", "HYG", "IEF", "^VIX", "^MOVE"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_trade = ctx.holdings.get("SPY", 0.0) != 0.0
        no_signal = None if in_trade else dict(FLAT)

        monthly = prices[SIGNALS].groupby(prices.index.to_period("M")).last()
        window = monthly.dropna().iloc[-MAX_MONTHS:]
        if len(window) < MIN_MONTHS:
            return dict(FLAT)
        if window.index[-1] != monthly.index[-1]:
            return no_signal

        std = window.std(ddof=1)
        if not bool(np.isfinite(std).all()) or bool((std <= 0.0).any()):
            return no_signal

        composite = ((window - window.mean()) / std).mean(axis=1)
        current = float(composite.iloc[-1])
        previous = float(composite.iloc[-2])

        if in_trade:
            if current <= float(composite.quantile(EXIT_QUANTILE)):
                return dict(FLAT)
            return None

        if current > float(composite.quantile(ENTRY_QUANTILE)) and current < previous:
            return dict(TRADE)
        return dict(FLAT)
