"""Time-series factor momentum on style ETF spreads.

Paper: Ehsani, S. and Linnainmaa, J. T. (2022), "Factor Momentum and the
Momentum Factor", The Journal of Finance. doi:10.1111/jofi.13131

Rules (meta.json "rules"):
1. Define five factor spreads from ETF pairs. Each is the long ETF's return
   minus the short ETF's return: size = IWM minus SPY; value = IWD minus IWF;
   momentum = MTUM minus SPY; quality = QUAL minus SPY; low volatility = USMV
   minus SPY.
2. At each month-end, for each factor compute the past 12-month return of the
   spread. Use the difference of the long ETF's and short ETF's log returns,
   from the close 252 sessions earlier to the current close.
3. If the 12-month spread return is greater than 0, the factor is long: weight
   +0.15 on its long ETF and -0.15 on its short ETF. If it is less than or
   equal to 0, the factor is short: weight -0.15 on its long ETF and +0.15 on
   its short ETF.
4. Sum the weights per ticker across the five factors. SPY gets the net weight
   from the factors that use it. The maximum gross exposure is 1.5, within the
   limit of 2, and the remainder is cash earning nothing.
5. Rebalance at month-end closes, with execution at the next session's close.
   The strategy is always invested. Skip a factor in any month where fewer than
   253 sessions of history exist for its ETFs.

Implementation notes
* lookback = 253 rows: the current close and the close 252 sessions earlier.
* A factor is skipped (contributes no weight) when either ETF lacks 253 rows
  or has a missing/non-positive price at either end of the window. If every
  factor is skipped, the portfolio is all cash.
* The engine's one forced initial decision is not a month-end; the latest
  close stands in for the month-end close there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 252
LEG_WEIGHT = 0.15
FACTORS = [
    ("IWM", "SPY"),   # size
    ("IWD", "IWF"),   # value
    ("MTUM", "SPY"),  # momentum
    ("QUAL", "SPY"),  # quality
    ("USMV", "SPY"),  # low volatility
]


def _log_return(series: pd.Series) -> float | None:
    """Log return from the close 252 sessions earlier to the current close."""
    if len(series) < LOOKBACK_SESSIONS + 1:
        return None
    start = float(series.iloc[-(LOOKBACK_SESSIONS + 1)])
    end = float(series.iloc[-1])
    if not (math.isfinite(start) and math.isfinite(end)) or start <= 0.0 or end <= 0.0:
        return None
    return math.log(end / start)


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IWD", "IWF", "MTUM", "QUAL", "USMV"]
    rebalance = "M"
    lookback = LOOKBACK_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        w = {t: 0.0 for t in self.universe}
        for long_etf, short_etf in FACTORS:
            r_long = _log_return(prices[long_etf])
            r_short = _log_return(prices[short_etf])
            if r_long is None or r_short is None:
                continue
            sign = 1.0 if (r_long - r_short) > 0.0 else -1.0
            w[long_etf] += sign * LEG_WEIGHT
            w[short_etf] -= sign * LEG_WEIGHT
        return {t: float(v) for t, v in w.items()}
