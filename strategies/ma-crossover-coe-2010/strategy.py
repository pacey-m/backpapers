"""20-day moving average crossover on individual stocks (long-short, price-weighted).

Paper: Coe, T. S. and Laosethaku, K. (2010), "Should Individual Investors Use
Technical Trading Rules to Attempt to Beat the Market?", American Journal of
Economics and Business Administration 2(3), 201-209. doi:10.3844/ajebasp.2010.201.209

Rules (meta.json "rules"):
1. Universe: on each trading day, every stock that is a member of the S&P 500 on
   that date.
2. For each stock, compute the simple moving average of its last 20 daily closes,
   including today's close.
3. A buy signal occurs on a day when the close moves above the 20-day average,
   having been at or below it before. A sell signal occurs on a day when the close
   moves below the average, having been at or above it before. A close exactly
   equal to the average gives no new signal.
4. Position of each stock: long after its most recent signal was a buy, short
   after it was a sell (a sell signal turns a long into a short and a buy signal
   turns a short into a long). The position is kept until the opposite signal, and
   repeated signals in the same direction add nothing. A stock with no signal yet
   in its available history, or without enough closes to compute one, is not held.
5. Price weighting, as if one share of every stock were held long or short: weight
   of stock i = side_i * P_i / sum of P_j over all held stocks, where side is +1
   or -1 and P is today's adjusted close. The sum of absolute weights is therefore
   100% of NAV (our choice of scale). The net exposure is whatever the mix of longs
   and shorts gives.
6. Signals and weights are recomputed at every daily close and traded at the next
   session's close (our choice). A stock that leaves the index is closed.

Implementation notes
* The last signal is searched for in the last 260 sessions, far longer than a
  stock stays on one side of its 20-day average. No state is kept between calls.
* "Before" is the latest earlier session with a known average, so a missing close
  does not hide a crossing. A stock keeps its side through such a gap, but is not
  held on a day without a close.
* "Exactly equal" allows for floating-point rounding in the average (a relative
  difference of at most 1e-9).
* Only held stocks are returned; every other stock gets weight 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MA_DAYS = 20
EQUAL_TOLERANCE = 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        average = prices.rolling(MA_DAYS, min_periods=MA_DAYS).mean()
        diff = prices - average
        diff = diff.mask(diff.abs() <= EQUAL_TOLERANCE * prices, 0.0)
        before = diff.ffill().shift(1)

        buys = (diff > 0.0) & (before <= 0.0)
        sells = (diff < 0.0) & (before >= 0.0)
        signals = pd.DataFrame(
            np.where(buys, 1.0, np.where(sells, -1.0, np.nan)),
            index=prices.index,
            columns=prices.columns,
        )
        side = signals.ffill().iloc[-1]

        close = prices.iloc[-1]
        held = side.notna() & (close > 0.0)
        if not held.any():
            return {}
        weight = side[held] * close[held] / close[held].sum()
        return {ticker: float(value) for ticker, value in weight.items()}
