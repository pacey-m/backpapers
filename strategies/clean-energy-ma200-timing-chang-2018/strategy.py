"""Clean Energy ETF 200-Day Moving Average Timing.

Paper: Chang, C.-L., Ilomäki, J., Laurila, H. and McAleer, M. J. (2018),
"Moving Average Market Timing in European Energy Markets: Production Versus
Emissions", Energies 11(12), 3281. doi:10.3390/en11123281

Rules (meta.json "rules"):
1. Universe: ICLN only; the rest of the capital is held in cash, which earns
   nothing.
2. Each trading day, compute the 200-day simple moving average of ICLN's
   adjusted close, using the latest close and the 199 sessions before it.
3. If the latest close is strictly above that moving average, the target weight
   is 100% ICLN. Otherwise the target weight is 0% (all cash).
4. No leverage and no shorting. Orders execute at the next session's close
   under the engine's standard convention.
5. Expected to be out of the market roughly 35-45% of the time, because clean
   energy equities spent long stretches below their 200-day average.

Implementation notes
* The target weight (1.0 or 0.0) is returned every session. With a single asset
  at 100% or 0%, holdings do not drift away from the target, so re-sending the
  same weight trades nothing.
* If fewer than 200 valid closes are available (or the latest close is
  missing), the strategy holds cash.
* lookback = 210 sessions gives a small margin over the 200 closes needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ICLN"
SMA_DAYS = 200


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices[TICKER].iloc[-SMA_DAYS:]
        if len(window) < SMA_DAYS or window.isna().any():
            return {TICKER: 0.0}
        sma = float(window.mean())
        close = float(window.iloc[-1])
        return {TICKER: 1.0 if close > sma else 0.0}
