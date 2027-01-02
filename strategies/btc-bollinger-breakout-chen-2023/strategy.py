"""Bitcoin 21-day, 3-sigma Bollinger band breakout.

Paper: Chen, A., Wang, Z. and Yang, M. (2023), "Testing the Applicability of the
Technical Trading Strategy in the Cryptocurrency Market", Journal of Finance and
Economics 11(4), 195-234. doi:10.12691/jfe-11-4-2

Rules (meta.json "rules"):
1. Each calendar day t, using BTC-USD daily closes up to and including day t,
   compute the middle line as the simple average of the last 21 closes. Compute
   the standard deviation of the same 21 closes (population formula, our
   choice). The upper band is the average plus 3 standard deviations and the
   lower band is the average minus 3 standard deviations.
2. Buy signal: the close of day t is strictly above that day's upper band. One
   such close is enough, with no extra percentage margin and no confirmation
   days (our choice).
3. Exit signal: the close of day t is strictly below that day's lower band. The
   position goes to cash; no short position is taken.
4. Hold 100% of NAV in BTC-USD if the most recent signal in the available price
   history was a buy. Hold 100% cash if the most recent signal was an exit, or
   if there has been no signal yet. Days without a signal leave the position
   unchanged. The paper does not report time in the market; we expect the rule
   to sit in cash for a substantial part of the time, from each downside break
   until the next upside break.
5. Decide after each daily close and trade at the next session's close. There is
   no stop-loss, profit target, fixed holding period or other filter.

Implementation notes
* expanding = True: the state is the latest band break in the whole price history
  the engine provides, so no position memory is needed.
* Missing closes are dropped before rolling. Days with fewer than 21 closes have
  no bands and give no signal.
* weights() returns None when the holding already matches the latest signal, so
  the position is not traded on days without a change.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
WINDOW = 21
NUM_STD = 3.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = WINDOW
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        rolling = close.rolling(WINDOW)
        middle = rolling.mean()
        band = NUM_STD * rolling.std(ddof=0)

        buys = (close > middle + band).to_numpy()
        exits = (close < middle - band).to_numpy()
        signals = buys[buys | exits]
        want_long = bool(signals.size) and bool(signals[-1])

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if want_long == held:
            return None
        return {TICKER: 1.0 if want_long else 0.0}
