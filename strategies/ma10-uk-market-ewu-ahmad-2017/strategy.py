"""10-day moving average timing on the UK market (EWU).

Paper: Ahmad, M. I., Guohui, W., Rafiq, M. Y., Hasan, M., Chohan, A.-U.-H. and
Sattar, A. (2017), "Assesing Performance of Moving Average Investment Timing
Strategy Over the UK Stock Market", The Journal of Developing Areas.
doi:10.1353/jda.2017.0077

Rules (meta.json "rules"):
1. Each session close, compute the 10-day simple moving average (SMA) of EWU's
   adjusted closes, including today's close.
2. If today's close is above the SMA, the target weight in EWU is 1.0 (fully
   invested, long only).
3. Otherwise the target weight is 0 and the capital stays in cash, which earns
   nothing.
4. Rebalance daily. Trades execute at the next session's close under the
   engine's standard cost model.
5. The rule is expected to be out of the market roughly 35-40% of the time.

Implementation notes
* "Above" is strict: close > SMA. The SMA window is the last 10 closes, today's
  included.
* With fewer than 10 valid closes, or a non-finite close or SMA, hold cash.
* The target weight is returned every session. A 100% position in one asset
  stays at 100% of NAV, so re-sending 1.0 while invested trades nothing
  material; trades occur only when the signal flips.
* lookback = 30 sessions comfortably covers the 10-close window.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWU"
SMA_DAYS = 10
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna()
        if len(closes) < SMA_DAYS:
            return {TICKER: 0.0}
        close = float(closes.iloc[-1])
        sma = float(closes.iloc[-SMA_DAYS:].mean())
        if not (math.isfinite(close) and math.isfinite(sma)):
            return {TICKER: 0.0}
        return {TICKER: LONG_WEIGHT if close > sma else 0.0}
