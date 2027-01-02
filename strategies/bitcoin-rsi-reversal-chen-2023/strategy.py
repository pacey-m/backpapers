"""Bitcoin 14-day RSI overbought/oversold reversal (86/32).

Paper: Chen, A., Wang, Z. and Yang, M. (2023), "Testing the Applicability of the
Technical Trading Strategy in the Cryptocurrency Market", Journal of Finance and
Economics 11(4), 195-234. doi:10.12691/jfe-11-4-2

Rules (meta.json "rules"):
1. Once per UTC day, use the daily closing prices of BTC-USD up to and including
   the decision day. Any trade is executed at the next day's close.
2. Compute the 14-day RSI for every day of the history as 100 * U / (U + D),
   where U is the plain sum of the positive daily close-to-close changes over the
   last 14 changes and D is the plain sum of the absolute values of the negative
   ones (no exponential or Wilder smoothing). If U + D is zero, set the RSI to 50
   (our choice).
3. Buy signal: yesterday's RSI was at or below 32 and today's RSI is above 32,
   meaning the RSI has just left the oversold zone. One day inside the zone is
   enough (our choice). On this signal set the BTC-USD weight to 1.0.
4. Exit signal: yesterday's RSI was at or above 86 and today's RSI is below 86,
   meaning the RSI has just left the overbought zone. One day inside the zone is
   enough (our choice). On this signal set the BTC-USD weight to 0. No short
   position is opened.
5. Between signals keep the current position, with no stop-loss and no fixed
   holding period. The position is long if the most recent signal in the
   available history was a buy, and cash if it was an exit or if no signal has
   occurred yet (our choice). The strategy sits in cash from each exit until the
   next buy signal; the paper does not report how much of the time that is.

Implementation notes
* expanding = True: ``prices`` holds the whole history, so the latest signal is
  found from all of it. lookback = 16 closes is the least that allows a signal
  (two consecutive RSI values).
* The target state is recomputed from the history at each decision. A weight is
  returned only when it differs from what is held (long or cash); otherwise
  ``None``, so the position is not rebalanced between signals. This also lets the
  first decision pick up the state from earlier signals.
* Each 14-change sum is computed directly from its own window (a convolution
  with ones), not as a running total, so a window without moves sums to exactly 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
RSI_PERIOD = 14
OVERSOLD = 32.0
OVERBOUGHT = 86.0
FLAT_RSI = 50.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = RSI_PERIOD + 2
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna().to_numpy(dtype=float)
        if close.size < RSI_PERIOD + 2:
            return None

        change = np.diff(close)
        window = np.ones(RSI_PERIOD)
        up = np.convolve(np.maximum(change, 0.0), window, mode="valid")
        down = np.convolve(np.maximum(-change, 0.0), window, mode="valid")
        total = up + down
        rsi = np.full(total.shape, FLAT_RSI)
        np.divide(100.0 * up, total, out=rsi, where=total > 0.0)

        buy = (rsi[:-1] <= OVERSOLD) & (rsi[1:] > OVERSOLD)
        sell = (rsi[:-1] >= OVERBOUGHT) & (rsi[1:] < OVERBOUGHT)
        signal_days = np.flatnonzero(buy | sell)
        want_long = signal_days.size > 0 and bool(buy[signal_days[-1]])

        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if want_long == is_long:
            return None
        return {TICKER: 1.0 if want_long else 0.0}
