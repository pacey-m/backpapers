"""Dollar 5/15-day moving average crossover against the euro and yen.

Paper: Ahmad, I., Ahmad, M. O., Alqarni, M. A., Almazroi, A. A. and Khalil, M. I. K.
(2021), "Using algorithmic trading to analyze short term profitability of Bitcoin",
PeerJ Computer Science 7, e337. doi:10.7717/peerj-cs.337

Rules (meta.json "rules"):
1. Run two independent halves, one for the euro and one for the yen, deciding at
   every weekday close. Each half is either flat or long the US dollar against
   its currency (a buy followed by a sale of the currency-per-dollar rate), and
   is never short the dollar.
2. For each half, use the rate quoted as units of the currency per US dollar
   (yen: USD_JPY; euro: 1 / EUR_USD). At each close compute the simple average
   of the last 5 session values and of the last 15, both including the current
   session. The averages may use sessions from before the current trading period
   (our choice).
3. Split time into consecutive, non-overlapping trading periods of 15 weekday
   sessions, counted from Monday 3 January 2011 (our choice of anchor). Each half
   starts every period flat.
4. Buy: on sessions 1 to 13 of a period, if the 5-day average of that rate is
   above 1.01 times its 15-day average and at the previous session it was not,
   that half goes long the dollar (long USD_JPY for the yen, short EUR_USD for
   the euro).
5. Sell: if the 5-day average of that rate is below 0.99 times its 15-day average
   and at the previous session it was not, that half closes its position. A later
   upward crossing in the same period buys again (our choice).
6. At the close of the 14th session of a period the target of both halves is
   flat, so the exit fills at the close of the 15th and last session. No position
   or signal carries into the next period (our choice).
7. Weights: a long-dollar yen half is +0.5 in USD_JPY, a long-dollar euro half is
   -0.5 in EUR_USD, and a flat half is 0 (equal halves are our choice). Send new
   weights only when a half's target changes, otherwise make no change. Each half
   is expected to be out of the market well over two thirds of the time.

Implementation notes
* The position of a date in its period comes from the count of weekdays since the
  anchor, not from row counts.
* Each half's target is the latest band crossing in the current period up to the
  decision date: long after an upward crossing, flat after a downward one or if
  there has been none. No state is kept between calls.
* A target is compared with ctx.holdings. Orders fill at the next close, so the
  holdings at a decision reflect the previous session's target. This also sends
  the current targets on the first decision.
* "Send new weights only when a half's target changes" is applied per half: the
  half whose target is unchanged is returned as None and is not rebalanced.
* A crossing needs the averages of both the current and the previous session, so
  at least 16 values.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOW = 5
LONG_WINDOW = 15
UPPER_BAND = 1.01
LOWER_BAND = 0.99
PERIOD = 15
LAST_SIGNAL_SESSION = 13
ANCHOR = "2011-01-03"
# Weight of each half when it is long the dollar.
LONG_DOLLAR = {"EUR_USD": -0.5, "USD_JPY": 0.5}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_JPY"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        days = prices.index.to_numpy().astype("datetime64[D]")
        count = np.busday_count(ANCHOR, days)
        periods = count // PERIOD
        session = int(count[-1] % PERIOD) + 1

        orders: dict[str, float | None] = {}
        for pair, weight in LONG_DOLLAR.items():
            # Units of the foreign currency per US dollar.
            rate = 1.0 / prices[pair] if pair == "EUR_USD" else prices[pair]
            wanted = session <= LAST_SIGNAL_SESSION and self._is_long(rate, periods)
            held = ctx.holdings.get(pair, 0.0) != 0.0
            if wanted == held:
                orders[pair] = None
            else:
                orders[pair] = weight if wanted else 0.0

        if all(order is None for order in orders.values()):
            return None
        return orders

    def _is_long(self, rate: pd.Series, periods: np.ndarray) -> bool:
        """True if the latest band crossing in the current period was upward."""
        short_avg = rate.rolling(SHORT_WINDOW).mean()
        long_avg = rate.rolling(LONG_WINDOW).mean()
        above = short_avg > UPPER_BAND * long_avg
        below = short_avg < LOWER_BAND * long_avg
        has_previous = long_avg.shift(1).notna()
        up = (above & ~above.shift(1, fill_value=False) & has_previous).to_numpy()
        down = (below & ~below.shift(1, fill_value=False) & has_previous).to_numpy()

        for i in range(len(periods) - 1, -1, -1):
            if periods[i] != periods[-1]:
                break
            if up[i]:
                return True
            if down[i]:
                return False
        return False
