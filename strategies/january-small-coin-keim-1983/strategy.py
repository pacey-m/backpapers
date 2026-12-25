"""January small-coin effect: smaller coins versus Bitcoin.

Paper: Keim, D. B. (1983), "Size-related anomalies and stock return
seasonality", Journal of Financial Economics 12(1), 13-32.
doi:10.1016/0304-405x(83)90025-9. The paper studies US stocks; applying it to
crypto is an extrapolation (see meta.json "replication").

Rules (meta.json "rules"):
1. Universe: the small-coin basket is LTC-USD, XRP-USD, XLM-USD, DASH-USD,
   ETC-USD and XMR-USD; the large-coin hedge is BTC-USD. Evaluate every
   calendar day t (UTC).
2. Holding window: a decision made on day t is filled at the close of day t+1
   and first earns the return of day t+2. The strategy wants to be in the
   position on day t exactly when the calendar date t+2 days falls in January,
   that is for t from 30 December to 29 January inclusive. The position is
   therefore held from the close of 31 December to the close of 31 January.
3. Entry: on the first day t inside the window on which no position is open
   (normally 30 December), set a total of +50% of NAV in the small-coin basket,
   split equally among the basket coins that have a price on day t (+1/12 each
   when all six do), and -50% of NAV in BTC-USD.
4. While inside the window with the position already open, return "no change":
   weights drift with prices and are not rebalanced.
5. Exit and rest of the year: on any day t outside the window (from 30 January
   to 29 December), set all weights to zero. The strategy is in cash about
   eleven months of each year.

Implementation notes
* "A position is open" means ctx.holdings is not empty.
* "Has a price on day t" means a positive, non-missing close in the last row.
* If BTC-USD has no price on day t, or no basket coin has one, nothing is
  entered (neither leg is held alone); entry is tried again the next day.
* A backtest that starts inside the window enters on its first decision date.
* Only the close of day t is needed, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

BASKET = ["LTC-USD", "XRP-USD", "XLM-USD", "DASH-USD", "ETC-USD", "XMR-USD"]
HEDGE = "BTC-USD"
LEG_WEIGHT = 0.50
DAYS_AHEAD = 2
HOLD_MONTH = 1


class Strategy(BaseStrategy):
    universe = ["LTC-USD", "XRP-USD", "XLM-USD", "DASH-USD", "ETC-USD", "XMR-USD", "BTC-USD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        first_earning_day = ctx.date + pd.Timedelta(days=DAYS_AHEAD)
        if first_earning_day.month != HOLD_MONTH:
            return {ticker: 0.0 for ticker in self.universe}
        if ctx.holdings:
            return None

        close = prices.iloc[-1]
        coins = [coin for coin in BASKET if close[coin] > 0.0]
        if not coins or not close[HEDGE] > 0.0:
            return None

        target = {coin: LEG_WEIGHT / len(coins) for coin in coins}
        target[HEDGE] = -LEG_WEIGHT
        return target
