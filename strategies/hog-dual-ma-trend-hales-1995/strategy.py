"""Hog futures dual moving average trend rule.

Paper: Hales, J. W. and Hayenga, M. L. (1995), "Technical Analysis and Market
Efficiency in the Live Hog Futures Market", Proceedings of the NCR-134
Conference on Applied Commodity Price Analysis, Forecasting, and Market Risk
Management. doi:10.22004/ag.econ.285651

Rules (meta.json "rules"):
1. Trade one market, CME lean hog futures (HE=F), and evaluate the rule on every
   session using daily closing (settlement) prices of the back-adjusted front
   contract.
2. Each session, compute the simple moving average of the last 5 daily closes
   and of the last 20 daily closes, both including the current close (the dual
   moving average is the paper's method; the 5 and 20 session lengths and the
   simple averaging are our choice).
3. The trend is up when the 5-day average is above the 20-day average and down
   when it is below; if they are exactly equal, the previous state carries over.
   On the session the trend turns up, set the weight to +1.0 (long, notional
   100% of NAV); on the session it turns down, set the weight to -1.0 (short).
   A turn reverses any opposite position. On all other sessions make no change,
   apart from the stop loss. Before the first turn the strategy is in cash
   (acting only on turns is our choice).
4. Stop loss: on a session with no trend turn, if the close has moved 5% or more
   against the open position relative to its entry price (long: close <= 0.95 x
   entry price; short: close >= 1.05 x entry price), set the weight to 0. The
   authors combine the rule with stop losses; the 5% level and checking it on
   closes are our choice.
5. After a stop-out, stay in cash until the next turn of the moving averages,
   which opens a new position in the new direction (our choice).

Implementation notes
* The trend state is computed over the whole HE=F history (expanding = True), so
  a tie carries the previous state however long ago it was set.
* The first session with a defined state is not a turn. The backtest therefore
  starts in cash and waits for the next crossover.
* "Exactly equal" allows for floating-point rounding: averages that differ by
  less than one part in 10^10 count as equal.
* The stop is a close-based stop: it is checked on daily closes only and fills
  at the next session's close. The entry price is the engine's, on the same
  back-adjusted basis as the closes.
* A turn takes precedence over the stop on the same session.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "HE=F"
FAST = 5
SLOW = 20
POSITION = 1.0
STOP_LOSS = 0.05
TIE_TOLERANCE = 1e-10


class Strategy(BaseStrategy):
    universe = ["HE=F"]
    rebalance = "D"
    lookback = SLOW + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna()
        if len(closes) <= SLOW:
            return None

        fast = closes.rolling(FAST).mean()
        slow = closes.rolling(SLOW).mean()
        gap = fast - slow
        band = TIE_TOLERANCE * slow.abs()
        # +1 = up, -1 = down; ties (and the warm-up) take the previous state.
        state = pd.Series(
            np.where(gap > band, 1.0, np.where(gap < -band, -1.0, np.nan)),
            index=closes.index,
        ).ffill()
        today = float(state.iloc[-1])
        yesterday = float(state.iloc[-2])

        if np.isfinite(yesterday) and today != yesterday:
            return {TICKER: today * POSITION}

        held = ctx.holdings.get(TICKER, 0.0)
        if held == 0.0:
            return None
        close = float(closes.iloc[-1])
        entry = float(ctx.entry_price[TICKER])
        long_stopped = held > 0.0 and close <= (1.0 - STOP_LOSS) * entry
        short_stopped = held < 0.0 and close >= (1.0 + STOP_LOSS) * entry
        if long_stopped or short_stopped:
            return {TICKER: 0.0}
        return None
