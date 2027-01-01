"""Williams %R(10) oversold dip buy on QQQ.

Paper: Rane, S. (2026), "Legends Versus the Index: A Preregistered Backtest of
Famous Traders' Published Rules", Zenodo. doi:10.5281/zenodo.24966072

Rules (meta.json "rules"):
1. Trade only QQQ, in a single position that is either 100% of NAV long or
   entirely in cash, never short and never leveraged.
2. At every session's close, compute QQQ's 10-session Williams %R:
   -100 x (highest high of the last 10 sessions, including today, minus today's
   close) / (highest high minus lowest low of those 10 sessions).
3. If flat and %R(10) is strictly below -90 at the close, buy QQQ with 100% of
   NAV at the next session's open. No 200-day or other trend filter is applied.
4. If long and QQQ's close is strictly above the previous session's high, sell
   the whole position at the next session's open. There is no stop-loss, profit
   target or time limit, and %R recovering is not an exit.
5. Otherwise leave the position as it is. Decisions are taken at the close and
   fill at the next open; cash earns nothing. The paper reports the rule was
   invested on only about 13% of days from 2017, so it is expected to be out
   most of the time.

Implementation notes
* Intraday mode with daily bars and a single "close" decision, which supplies
  highs and lows and fills at the next session's open.
* The 10-session window includes the decision session. The "previous session's
  high" is the high of the bar before it.
* If the 10-session highest high equals the lowest low, %R is undefined and
  there is no entry. No signal is given with fewer than 10 bars.
* A flat position checks only the entry and a long one only the exit, so there
  is never a sale and repurchase at the same open. The exit can fire at the
  close of the entry session.
* None ("no change") is returned whenever the position stays as it is.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
WINDOW = 10
ENTRY_LEVEL = -90.0


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["high", "low", "close"]
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW:
            return None

        high = prices["high"][TICKER]
        low = prices["low"][TICKER]
        close = float(prices["close"][TICKER].iloc[-1])

        if ctx.holdings.get(TICKER, 0.0) > 0.0:
            if close > float(high.iloc[-2]):
                return {TICKER: 0.0}
            return None

        highest = float(high.iloc[-WINDOW:].max())
        lowest = float(low.iloc[-WINDOW:].min())
        if highest <= lowest:
            return None
        percent_r = -100.0 * (highest - close) / (highest - lowest)
        if percent_r < ENTRY_LEVEL:
            return {TICKER: 1.0}
        return None
