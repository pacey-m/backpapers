"""Time-series factor momentum on ETF factor spreads.

Paper: Gupta, T. and Kelly, B. (2019), "Factor Momentum Everywhere",
The Journal of Portfolio Management 45(3), 13-36. doi:10.3905/jpm.2019.45.3.013

Rules (meta.json "rules"):
1. Define five factor spreads, each as a long ETF minus a short ETF:
   size = IWM minus SPY; value = IVE minus IVW; momentum = MTUM minus SPY;
   low volatility = USMV minus SPY; quality = QUAL minus SPY.
2. At each month-end, compute each spread's trailing 12-month return as (the
   long ETF's total return over the last 252 sessions) minus (the short ETF's
   total return over the same 252 sessions), using adjusted closes.
3. Signal for a factor = +1 if that return is above 0, otherwise -1.
4. Target weight: for each factor, add +0.2*signal to the long ETF and
   -0.2*signal to the short ETF. Sum the weights per ticker across factors
   (SPY and others may net out). Gross exposure is at most 2.0 and net
   exposure is near zero.
5. Rebalance monthly at the last session of the month. There is no cash yield
   and no stop-loss.
6. The position is always invested, long or short each spread, so the
   strategy is never out of the market; it is market-neutral by construction.

Implementation notes
* The 252-session total return is close[t] / close[t-252] - 1 on adjusted
  closes, so it needs 253 rows; lookback = 300 leaves room.
* A spread return of exactly 0 (or a non-finite one) gives signal -1, the
  "otherwise" branch of rule 3.
* Weights are summed per ticker as integer multiples of 0.2 (units), then
  scaled, to keep floating-point error out of the netting. With all five
  factors pointing the same way the gross is exactly 2.0.
* The engine's forced initial decision (not a month-end) uses the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
FACTOR_WEIGHT = 0.2
FACTORS = [
    ("IWM", "SPY"),   # size
    ("IVE", "IVW"),   # value
    ("MTUM", "SPY"),  # momentum
    ("USMV", "SPY"),  # low volatility
    ("QUAL", "SPY"),  # quality
]


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IVE", "IVW", "MTUM", "USMV", "QUAL"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        base = prices.iloc[-1 - WINDOW]
        total_return = last / base - 1.0

        units = {t: 0 for t in self.universe}
        for long_t, short_t in FACTORS:
            spread = float(total_return[long_t]) - float(total_return[short_t])
            signal = 1 if (math.isfinite(spread) and spread > 0.0) else -1
            units[long_t] += signal
            units[short_t] -= signal

        return {t: float(u * FACTOR_WEIGHT) for t, u in units.items()}
