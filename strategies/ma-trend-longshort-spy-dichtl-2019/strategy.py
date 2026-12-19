"""S&P 500 moving-average trend rule (long/short).

Paper: Dichtl, H. (2019), "Investing in the S&P 500 index: Can anything beat
the buy-and-hold strategy?", Review of Financial Economics.
doi:10.1002/rfe.1078

Rules (meta.json "rules"):
1. Each session close, compute the 200-session simple moving average of SPY
   adjusted closes, including the current close.
2. If the close is above the average, target weight is +1.0 in SPY; if it is
   at or below, target weight is -1.0.
3. Do not trade while the sign of the position is unchanged; rebalance daily,
   executing at the next session's close.
4. No position until 200 sessions of history exist. Cash earns nothing. Expect
   the strategy to be short roughly 20-30% of the time.

Implementation notes
* The current position's sign is read from ctx.holdings. If the target sign
  equals the held sign, the strategy returns None (no trade), so the position
  drifts with SPY between flips rather than being reset to +/-1.0 every day.
  When the sign flips (or nothing is held yet), the full +/-1.0 target is sent.
* The SMA uses only closes up to and including the decision date (the last
  200 rows of the window). With fewer than 200 valid closes, nothing is held
  and the strategy returns None.
* lookback = 250 sessions leaves headroom above the 200 needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SMA_WINDOW = 200
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 250

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna()
        if len(closes) < SMA_WINDOW:
            return None
        sma = float(closes.iloc[-SMA_WINDOW:].mean())
        close = float(closes.iloc[-1])
        target = WEIGHT if close > sma else -WEIGHT

        held = float(ctx.holdings.get(TICKER, 0.0))
        if held != 0.0 and (held > 0.0) == (target > 0.0):
            return None
        return {TICKER: target}
