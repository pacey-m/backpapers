"""EMA trend following on Indonesian equities (EIDO).

Paper: Rudiawarni, F. A., Sulistiawan, D. and Feliana, Y. K. (2019),
"Examining Trading Strategies Using Trend Following Indicators for Indonesian
Stock Market", International Journal of Trade and Global Markets.
doi:10.1504/ijtgm.2020.104921

Rules (meta.json "rules"):
1. Each session close, compute the 100-session exponential moving average
   (EMA, span 100, adjust=False, seeded with the first available close in the
   window) of EIDO's adjusted close.
2. If the close is above its EMA, the target weight in EIDO is 1.0 (buy
   signal); if the close is at or below the EMA, the target weight is 0 (sell
   signal, held in cash, no shorting).
3. Daily decision, executed at the next close. Uninvested cash earns nothing.
4. The strategy is expected to be out of the market roughly 35-45% of the time.

Implementation notes
* The EMA is pandas ``ewm(span=100, adjust=False)`` over the whole window passed
  in. It is seeded with the window's first close, so the result depends on the
  window length; lookback is fixed at 700 sessions (about 2.8 years), which makes
  the seed's influence negligible (its weight decays as (99/101)^699).
* Rule 4 is a descriptive expectation, not a trading rule, so it is not coded.
* The target weight (1.0 or 0.0) is returned every session. With a single asset
  at 100% of NAV, the holding does not drift from 1.0, so re-sending it costs
  nothing; trades occur only when the signal flips.
* A NaN close or EMA (should not happen with full data coverage) means no position.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
EMA_SPAN = 100
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        if close.empty:
            return {TICKER: 0.0}
        ema = close.ewm(span=EMA_SPAN, adjust=False).mean()
        last_close = float(close.iloc[-1])
        last_ema = float(ema.iloc[-1])
        if math.isnan(last_close) or math.isnan(last_ema):
            return {TICKER: 0.0}
        return {TICKER: LONG_WEIGHT if last_close > last_ema else 0.0}
