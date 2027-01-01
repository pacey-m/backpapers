"""Bullish moving-average ribbon, next-session open to close.

Paper: Zhang, H. (2026), "Testing the Premises Behind Popular Technical-Analysis
Scripts under Pre-Registration", arXiv:2612.02302. https://arxiv.org/abs/2612.02302

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM, NVDA, AAPL, MSFT, AMZN, GOOGL, META, TSLA and AVGO.
   These are the paper's names except IBIT, which is left out because its price
   history is too short for the engine.
2. Once per session, at the close, evaluate each name using daily closes up to
   and including that session's close.
3. A name qualifies when all three hold: its close is strictly above its
   5-session simple moving average; that 5-session average is strictly above its
   20-session simple moving average; and its close is strictly above its
   60-session simple moving average. Each average includes the current session.
   Simple averages are used (our choice).
4. Buy each qualifying name at the next session's open (decision at "close") and
   sell it at that same session's close (a zero-target decision at "close-1").
   No position is held overnight. A name that qualifies again is bought again at
   the following open.
5. Split 100% of NAV equally among the qualifying names of the session, long only
   with no leverage (our choice). If no name qualifies, stay entirely in cash
   for that session.

Implementation notes
* Daily bars. The "close-1" decision fills at the session's close and only sets
  every weight to zero; it computes no signal. The "close" decision computes the
  signal, including that session's close, and fills at the next session's open.
  Early-close sessions work the same way.
* A name needs 60 closes, with none missing, to be eligible; otherwise it does
  not qualify.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 5
MID = 20
SLOW = 60


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "IWM", "NVDA", "AAPL", "MSFT",
        "AMZN", "GOOGL", "META", "TSLA", "AVGO",
    ]
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "1Day"
    lookback = SLOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        if not ctx.is_close or len(prices) < SLOW:
            return target

        close = prices.iloc[-1]
        sma_fast = prices.iloc[-FAST:].mean(skipna=False)
        sma_mid = prices.iloc[-MID:].mean(skipna=False)
        sma_slow = prices.iloc[-SLOW:].mean(skipna=False)
        qualifies = (close > sma_fast) & (sma_fast > sma_mid) & (close > sma_slow)

        names = [t for t in self.universe if bool(qualifies[t])]
        for t in names:
            target[t] = 1.0 / len(names)
        return target
