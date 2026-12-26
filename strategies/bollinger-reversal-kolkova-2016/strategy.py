"""Bollinger band reversal on EUR/USD.

Paper: Kolkova, A. and Lenertova, L. (2016), "Binary Options As A Modern
Fenomenon Of Financial Business", International Journal of Entrepreneurial
Knowledge 4(1). doi:10.37335/ijek.v4i1.37

Rules (meta.json "rules"):
1. Trade EUR_USD only, deciding once per session (every weekday) on daily
   closing rates.
2. On each decision date compute the middle band as the simple average of the
   last 20 closes, including the decision date's. Compute the standard deviation
   of the same 20 closes (population formula, dividing by 20).
3. The upper band is the middle band plus 2 standard deviations. The lower band
   is the middle band minus 2 standard deviations.
4. When flat: if the close is strictly below the lower band, go long EUR_USD
   with a weight of +1.0 (100% of NAV).
5. When flat: if the close is strictly above the upper band, go short EUR_USD
   with a weight of -1.0.
6. When flat and the close is on or inside the bands, stay flat.
7. Each position is held for exactly 3 sessions after it is filled. Orders fill
   at the next session's close, so for a signal on session t the position is
   entered at the close of t+1, the exit is decided on session t+3 and it fills
   at the close of t+4.
8. While a position is open, new band signals are ignored: no adding, reversing
   or extending the holding period.
9. On the exit decision date (t+3) set the weight to 0, whatever the bands show
   that day. A new entry can be signalled from the following session.
10. Capital not used by a position stays in cash. The strategy is expected to be
    flat most of the time (roughly three quarters of sessions or more).

Implementation notes
* The engine's entry date is the fill session (t+1), so the exit is decided once
  2 sessions have passed since entry (session t+3).
* An order fills at the next session's close, before that session's decision is
  taken, so ctx.holdings already shows it and no order is ever left pending.
* "No change" (None) is returned while a position is being held, while flat
  without a signal, and until 20 closes exist.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIR = "EUR_USD"
BAND_WINDOW = 20
BAND_WIDTH = 2.0
EXIT_AFTER_SESSIONS = 2  # sessions since the fill at which the exit is decided
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["EUR_USD"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if PAIR in ctx.holdings:
            if ctx.sessions_held(PAIR, prices) >= EXIT_AFTER_SESSIONS:
                return {PAIR: 0.0}
            return None

        window = prices[PAIR].dropna().iloc[-BAND_WINDOW:]
        if len(window) < BAND_WINDOW:
            return None

        middle = float(window.mean())
        deviation = float(window.std(ddof=0))
        close = float(window.iloc[-1])

        if close < middle - BAND_WIDTH * deviation:
            return {PAIR: POSITION}
        if close > middle + BAND_WIDTH * deviation:
            return {PAIR: -POSITION}
        return None
