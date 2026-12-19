"""MACD crossover long-short on Southeast Asian country ETFs.

Paper: Tharavanij, P., Siraprapasiri, V. and Rajchamaha, K. (2015),
"Performance of technical trading rules: evidence from Southeast Asian stock
markets", SpringerPlus 4:552. doi:10.1186/s40064-015-1334-7

Rules (meta.json "rules"):
1. Universe: THD, EWM, EWS, EIDO, EPHE. Each gets an equal slice of 20% of NAV.
2. Each day, compute for each ETF the 12-day EMA and 26-day EMA of adjusted
   closes (alpha = 2/(N+1)). MACD = EMA12 - EMA26. Signal line = 9-day EMA of
   MACD.
3. If MACD > signal line on a decision date, the target weight is +0.20.
   Otherwise it is -0.20.
4. The position is state-based: it is held until MACD crosses to the other side
   of the signal line, then it flips. In other words, the weight follows the
   sign of MACD minus signal.
5. Gross exposure is always 1.0 once all five ETFs have enough history. The
   strategy is always invested, long or short in each ETF, and net exposure
   varies between -1 and +1.
6. Use at least 100 sessions of history to warm up the EMAs. Skip an ETF
   (weight 0) until then.

Implementation notes
* EMAs are recursive (pandas ewm with adjust=False, alpha = 2/(N+1)) and are
  seeded with the first close of the window, as stated in meta.replication.
  They run over the whole window passed in (lookback = 700 sessions), so the
  effect of the seed on the latest values is negligible.
* NaN closes (an ETF without history at the start of the window) are dropped
  per ticker; an ETF with fewer than 100 valid closes gets weight 0.
* MACD exactly equal to the signal line counts as "otherwise" (-0.20).
* The full target vector is returned every day (as the extraction notes say),
  so drifted positions are reset to +/-20% at each daily decision.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 12
SLOW = 26
SIGNAL = 9
MIN_HISTORY = 100
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["THD", "EWM", "EWS", "EIDO", "EPHE"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            close = prices[t].dropna()
            if len(close) < MIN_HISTORY:
                out[t] = 0.0
                continue
            ema_fast = close.ewm(span=FAST, adjust=False).mean()
            ema_slow = close.ewm(span=SLOW, adjust=False).mean()
            macd = ema_fast - ema_slow
            signal = macd.ewm(span=SIGNAL, adjust=False).mean()
            diff = float(macd.iloc[-1] - signal.iloc[-1])
            if diff != diff:  # NaN guard
                out[t] = 0.0
            else:
                out[t] = SLICE if diff > 0.0 else -SLICE
        return out
