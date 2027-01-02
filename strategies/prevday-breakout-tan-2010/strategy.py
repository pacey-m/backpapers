"""Previous-day high/low breakout in WTI crude oil futures.

Paper: Tan, G. (2010), "Key to Trading Profits - Matching the Probability
Distribution of a Contract with an Appropriate Mechanical Trading Strategy",
International Journal of Economics and Finance 2(2), 3-11. doi:10.5539/ijef.v2n2p3

Rules (meta.json "rules"):
1. Trade only WTI crude oil futures (CL=F, front contract). Check the signal on
   every session (daily rebalancing), using that session's daily high and low and
   those of the session before it.
2. Buy signal: today's high is strictly above the previous session's high (on the
   exchange's price grid, at least one tick above it).
3. Sell signal: today's low is strictly below the previous session's low (at
   least one tick below it).
4. If a session gives both a buy and a sell signal, the order of the two breaks
   cannot be known from daily data, so the position is left unchanged (our
   choice). A session with neither signal also leaves it unchanged.
5. Stop and reverse: a long is held until a sell signal turns it into a short,
   and a short is held until a buy signal turns it into a long. A repeated signal
   in the direction already held changes nothing and never adds to the position.
6. The position is always the same size, long or short: weight +1.0 when long and
   -1.0 when short (notional equal to 100% of NAV, standing for the paper's
   single contract; the sizing relative to NAV is our choice). Trade only when the
   direction changes.
7. A signal seen on one session is traded at the next session's close, not at the
   breakout price the paper assumes (forced by the engine).
8. On the first backtest date, take the side of the most recent session in the
   available history that had exactly one of the two signals (our choice); stay in
   cash if there is none.

Implementation notes
* The desired side is that of the latest session, up to and including the
  decision date, with exactly one signal. This covers rules 4, 5 and 8. If the
  position already has that sign, nothing is traded.
* expanding = True so that rule 8 can search all available history.
* Futures prices are back-adjusted, so the one-tick margin is applied as a
  strictly higher high or lower low, with a tiny relative tolerance against
  floating-point noise.
* A pair of sessions with any of its four highs and lows missing gives no signal.
* Rule 7 is the engine's execution lag.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "CL=F"
POSITION = 1.0
TOLERANCE = 1e-9


class Strategy(BaseStrategy):
    universe = ["CL=F"]
    rebalance = "D"
    lookback = 2
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        high = ctx.bars["high"][TICKER].to_numpy(dtype=float)
        low = ctx.bars["low"][TICKER].to_numpy(dtype=float)

        # Element i compares session i + 1 with the session before it.
        buy = high[1:] > high[:-1] * (1.0 + TOLERANCE)
        sell = low[1:] < low[:-1] * (1.0 - TOLERANCE)
        complete = np.isfinite(high) & np.isfinite(low)
        known = complete[1:] & complete[:-1]

        signals = np.flatnonzero(known & (buy != sell))
        if signals.size == 0:
            return None
        side = POSITION if buy[signals[-1]] else -POSITION

        if ctx.holdings.get(TICKER, 0.0) * side > 0.0:
            return None
        return {TICKER: side}
