"""Price vs 50-day moving average with a 1% band, applied to each S&P 500 stock.

Paper: Masry, M. (2017), "The Impact of Technical Analysis on Stock Returns in
an Emerging Capital Markets (ECM's) Country: Theoretical and Empirical Study",
International Journal of Economics and Finance 9(3), 91-107.
doi:10.5539/ijef.v9n3p91

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Let N be the number of
   members on that date.
2. Each day, for every member with at least 50 closes, compute MA50, the simple
   average of the last 50 daily closes including today. This is the paper's
   (1,50,1) rule: the short average is the 1-day average, i.e. the close itself.
3. Signal per stock: it becomes long when close*(1-0.01) > MA50. It becomes flat
   (cash) when close*(1+0.01) < MA50. Otherwise it keeps its previous state.
4. Reconstruct the previous state by running this state machine day by day over
   the available history window (about 300 sessions of warm-up). Start every
   stock flat, using the first date with a valid MA50.
5. Target weights: each stock in the long state gets weight 1/N, where N is the
   total number of current members, not only the long ones. All other stocks
   get 0. The remainder is held as cash, earning nothing. No shorting, gross
   exposure at most 1.
6. Rebalance daily. Expect the portfolio to be partly in cash, typically 30-50%
   of the time per stock.

Implementation notes
* The state machine is vectorised: each day is an event "go long" (1), "go flat"
  (0) or "no change" (NaN); forward-filling the events and filling the leading
  gap with 0 gives exactly the day-by-day state, starting flat. Days without a
  valid MA50 (fewer than 50 closes in the last 50 rows) give no event, so the
  state is held across them.
* N is the number of today's columns with a price on the decision date (the
  extraction notes: current members that have price data). Members with fewer
  than 50 closes count in N but stay flat.
* The state is recomputed from the ``lookback`` window on every call, so no
  state is kept between calls. Stocks that left the index are not in today's
  columns and are sold by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MA_WINDOW = 50
BAND = 0.01


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices.astype(float)
        last = closes.iloc[-1]
        members = last.index[last.notna()]
        n = len(members)
        if n == 0:
            return {}

        ma = closes.rolling(MA_WINDOW, min_periods=MA_WINDOW).mean()
        go_long = (closes * (1.0 - BAND)) > ma
        go_flat = (closes * (1.0 + BAND)) < ma

        events = pd.DataFrame(np.nan, index=closes.index, columns=closes.columns)
        events = events.mask(go_long, 1.0).mask(go_flat, 0.0)
        state = events.ffill().fillna(0.0).iloc[-1]

        longs = sorted(t for t in members if state[t] > 0.5)
        w = 1.0 / n
        return {str(t): float(w) for t in longs}
