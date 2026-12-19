"""Trend-regime tactical allocation for a balanced portfolio.

Paper: Flint, E. J., Chikurunhe, F. and Seymour, A. (2019), "Regime-based
tactical allocation for equity factors and balanced portfolios", South African
Actuarial Journal 19(1). doi:10.4314/saaj.v19i1.2

Rules (meta.json "rules"):
1. At each month-end, compute the 10-month simple moving average of SPY
   month-end closes (the current month-end close and the nine before it).
2. Risk-on regime: SPY close above its 10-month average. Target weights:
   SPY 30%, EFA 20%, EEM 10%, VNQ 10%, IEF 20%, GLD 10%, TLT 0%, cash 0%.
3. Risk-off regime: SPY close at or below its 10-month average. Target weights:
   SPY 5%, EFA 5%, EEM 0%, VNQ 0%, IEF 40%, TLT 20%, GLD 15%, with the
   remaining 15% in cash.
4. Weights are long-only and sum to at most 100%. Cash earns nothing.
   Rebalance to the target weights at each month-end, with trades executing at
   the next session's close.
5. Expected to be in the risk-off regime roughly 20-25% of months.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the last row, so it is the "current month-end close".
  (The engine's forced initial decision, two sessions before OOS_START, is not a
  month-end; there the latest close stands in for it.)
* If fewer than 10 month-end closes are available, or the average cannot be
  computed, the risk-on weights are held (per the extraction notes).
* Rule 5 is a descriptive expectation, not a trading rule; nothing implements it.
* Execution at the next session's close is handled by the engine.
* lookback = 260 sessions (about 12 months) always contains at least 10 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
SIGNAL = "SPY"

RISK_ON = {
    "SPY": 0.30,
    "EFA": 0.20,
    "EEM": 0.10,
    "VNQ": 0.10,
    "IEF": 0.20,
    "TLT": 0.00,
    "GLD": 0.10,
}
RISK_OFF = {
    "SPY": 0.05,
    "EFA": 0.05,
    "EEM": 0.00,
    "VNQ": 0.00,
    "IEF": 0.40,
    "TLT": 0.20,
    "GLD": 0.15,
}


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "VNQ", "IEF", "TLT", "GLD"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spy = prices[SIGNAL].dropna()
        month_end = spy.groupby(spy.index.to_period("M")).last()
        target = RISK_ON
        if len(month_end) >= SMA_MONTHS:
            sma = float(month_end.iloc[-SMA_MONTHS:].mean())
            close = float(spy.iloc[-1])
            if math.isfinite(sma) and math.isfinite(close) and close <= sma:
                target = RISK_OFF
        return {t: float(target[t]) for t in self.universe}
