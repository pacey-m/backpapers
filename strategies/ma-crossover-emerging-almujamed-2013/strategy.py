"""50/200-day moving-average crossover on emerging-market equities.

Paper: Almujamed, H. I., Fifield, S. G. M. and Power, D. (2013), "An
investigation of the role of technical analysis in Kuwait", Qualitative
Research in Financial Markets. doi:10.1108/17554171311308959

Rules (meta.json "rules"):
1. Each session, compute the 50-day and 200-day simple moving averages of
   EEM's adjusted close, including the current day.
2. If the 50-day average is above the 200-day average, the target weight in
   EEM is 1.0.
3. Otherwise the target weight is 0 and the capital stays in cash, which earns
   nothing.
4. Do not trade before 200 sessions of history exist. The strategy is expected
   to be out of the market roughly 30-40% of the time.

Implementation notes
* The signal uses the decision day's close; the engine fills at the next
  session's close.
* With fewer than 200 valid closes in the window the target is cash (0.0).
* The target is 1.0 or 0.0 every session. When the current position already
  matches the target, the strategy returns None (no trade). A fully invested
  single-asset position stays at 100% of NAV as prices move, so this is the
  same portfolio as re-sending 1.0 each day, without the needless trades.
* lookback = 260 sessions comfortably holds the 200 closes needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
SHORT_WINDOW = 50
LONG_WINDOW = 200
INVESTED = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        held = ctx.holdings.get(TICKER, 0.0) != 0.0

        if len(close) < LONG_WINDOW:
            target_long = False
        else:
            sma_short = float(close.iloc[-SHORT_WINDOW:].mean())
            sma_long = float(close.iloc[-LONG_WINDOW:].mean())
            target_long = sma_short > sma_long

        if target_long == held:
            return None
        return {TICKER: INVESTED if target_long else 0.0}
