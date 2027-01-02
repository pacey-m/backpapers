"""S&P 500 turning-point rule with 9- and 2-month moving averages.

Paper: Prentis, E. L. (2011), "Evidence on a New Stock Trading Rule that Produces
Higher Returns with Lower Risk", International Journal of Economics and Finance
3(1). doi:10.5539/ijef.v3n1p92

Rules (meta.json "rules"):
1. The portfolio is always 100% in one of two assets: SPY (in the market) or BIL
   (3-month T-bill account). Signals come from the S&P 500 index ^GSPC.
   Decisions are made after the close of the last session of each month and trade
   at the close of the next session.
2. At each month-end t, take the month's closing price (close of the last
   session) and opening price (open of the first session of month t) of ^GSPC.
   Compute the 9-month simple moving average SMA9(t) and the 2-month simple
   moving average SMA2(t) of month-end closes, both including month t.
3. Compute the slopes as one-month changes in index points:
   m9(t) = SMA9(t) - SMA9(t-1) and m2(t) = SMA2(t) - SMA2(t-1).
4. Sell signal, checked while in SPY: m9(t) <= tan(355 degrees), and
   m2(t) <= tan(353 degrees), and the month's open or close (either one is
   enough) is at or below SMA9(t). When all hold, move everything to BIL.
5. Buy signal, checked while in BIL: m9(t) >= tan(5 degrees), and no sell signal
   was declared at either of the two previous month-ends (t-1 or t-2). When both
   hold, move everything to SPY. No 2-month slope or price condition applies.
6. If the relevant signal does not occur, keep the current holding.
7. Starting state: at the first month-end with enough history to compute m9, be
   in SPY if m9 > 0, otherwise in BIL. Then apply the sell and buy rules month by
   month up to the decision date.

Implementation notes
* The state machine is replayed from the first price on every call (hence
  expanding = True), so no state is kept between calls.
* The starting month only sets the state; the sell and buy rules apply from the
  following month.
* A month's open is the open of its first session. If it is missing, only the
  close is tested.
* Only completed months are used. On a decision date that is not a month-end (the
  engine's forced initial decision), the unfinished month is left out and the
  state of the last month-end applies.
* ^GSPC is used for signals only and always has weight 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^GSPC"
LONG_MONTHS = 9
SHORT_MONTHS = 2
BUY_M9 = math.tan(math.radians(5.0))
SELL_M9 = math.tan(math.radians(355.0))
SELL_M2 = math.tan(math.radians(353.0))
SELL_BLOCK_MONTHS = 2


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL", "^GSPC"]
    rebalance = "M"
    lookback = 220
    expanding = True
    fields = ["open"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        months = prices.index.to_period("M")
        first_of_month = ~months.duplicated(keep="first")
        last_of_month = ~months.duplicated(keep="last")

        closes = prices[SIGNAL].to_numpy(dtype=float)[last_of_month]
        opens = ctx.bars["open"][SIGNAL].to_numpy(dtype=float)[first_of_month]
        if not ctx.is_month_end:
            closes, opens = closes[:-1], opens[:-1]

        monthly = pd.Series(closes)
        sma_long = monthly.rolling(LONG_MONTHS).mean()
        sma9 = sma_long.to_numpy()
        m9 = sma_long.diff().to_numpy()
        m2 = monthly.rolling(SHORT_MONTHS).mean().diff().to_numpy()

        known = np.flatnonzero(~np.isnan(m9))
        if len(known) == 0:
            return None

        start = int(known[0])
        invested = bool(m9[start] > 0.0)
        last_sell: int | None = None
        for i in range(start + 1, len(closes)):
            if invested:
                below = opens[i] <= sma9[i] or closes[i] <= sma9[i]
                if m9[i] <= SELL_M9 and m2[i] <= SELL_M2 and below:
                    invested = False
                    last_sell = i
            elif m9[i] >= BUY_M9 and (last_sell is None or i - last_sell > SELL_BLOCK_MONTHS):
                invested = True

        return {
            "SPY": 1.0 if invested else 0.0,
            "BIL": 0.0 if invested else 1.0,
            SIGNAL: 0.0,
        }
