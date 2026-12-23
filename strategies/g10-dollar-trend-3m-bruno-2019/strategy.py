"""G10 dollar 3-month basket momentum.

Paper: Bruno, V. G. and Shin, H. S. (2019), "Currency Depreciation and
Emerging Market Corporate Distress", Management Science.
doi:10.1287/mnsc.2018.3280
(The paper has no trading rule; the rule below is the library's own assumption,
see meta.replication.deviations.)

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CAD, USD_CHF.
   Rebalance on the last session of each month.
2. For each pair compute the dollar return over the last 63 weekday sessions up
   to the decision date: for pairs where USD is the quote currency (EUR_USD,
   GBP_USD, AUD_USD, NZD_USD) it is -(P_t/P_{t-63} - 1); for pairs where USD is
   the base (USD_JPY, USD_CAD, USD_CHF) it is +(P_t/P_{t-63} - 1).
3. Basket signal = simple average of the seven dollar returns.
4. If the signal is > 0, go long the dollar: weight -1/7 on each of EUR_USD,
   GBP_USD, AUD_USD, NZD_USD and +1/7 on each of USD_JPY, USD_CAD, USD_CHF.
5. If the signal is <= 0, go short the dollar: reverse all signs (+1/7 on the
   USD-quote pairs, -1/7 on the USD-base pairs).
6. Gross exposure is 1.0 and the strategy is always invested. Hold until the
   next month-end.

Implementation notes
* P_t is the last row of ``prices`` (the decision date) and P_{t-63} the row 63
  sessions earlier, so 64 prices are needed; lookback = 80 leaves headroom.
* Weekday sessions follow the engine's 24/5 forex calendar.
* With rebalance "M" the target weights are re-sent each month-end, so the
  positions are reset to exactly +/-1/7 every month (holdings drift in between).
* The engine's forced first decision is not a month-end; the same rule applies
  there using the latest close.
* If a needed price is missing or non-positive, the signal is undefined and the
  strategy holds nothing (should not happen with the engine's gap-free data).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 63
USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CAD", "USD_CHF"]
LEG = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LOOKBACK_SESSIONS + 1:
            return {}
        now = prices.iloc[-1]
        then = prices.iloc[-1 - LOOKBACK_SESSIONS]

        dollar_returns = []
        for t in self.universe:
            p1, p0 = float(now[t]), float(then[t])
            if not (math.isfinite(p1) and math.isfinite(p0)) or p0 <= 0.0 or p1 <= 0.0:
                return {}
            r = p1 / p0 - 1.0
            dollar_returns.append(-r if t in USD_QUOTE else r)

        signal = sum(dollar_returns) / len(dollar_returns)
        usd_sign = 1.0 if signal > 0.0 else -1.0  # +1 = long the dollar

        out: dict[str, float] = {}
        for t in USD_QUOTE:
            out[t] = -usd_sign * LEG
        for t in USD_BASE:
            out[t] = usd_sign * LEG
        return out
