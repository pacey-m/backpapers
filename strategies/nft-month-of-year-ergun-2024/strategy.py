"""Month-of-the-year effect in NFT coins and Bitcoin.

Paper: Ergün, Z. C. (2024), "Calendar Anomalies in NFT Coins", Ekonomi, Politika
& Finans Araştırmaları Dergisi 9(1), 43-60. doi:10.30784/epfad.1393529

The paper measures the calendar pattern with GARCH regressions and tests no
trade on it: the trading rule is ours.

Rules (meta.json "rules"):
1. Trade four coins: BTC-USD, MANA-USD, XTZ-USD and STX4847-USD (Stacks). Each
   has a fixed slice of 25% of NAV (our choice). A slice is long its coin in
   that coin's months and is in cash otherwise. There are no short positions and
   no filters.
2. Bitcoin (BTC-USD) is held in January, February and March.
3. Decentraland (MANA-USD) and Tezos (XTZ-USD) are each held in January and
   February.
4. Stacks (STX4847-USD) is held in January, April and May.
5. A month's position must earn every daily close-to-close return dated in that
   month. The run is daily on the 24/7 crypto calendar. On each decision date t,
   take the calendar month of t plus 2 days and set each coin's target to 25% if
   that month is in its list, otherwise 0. With execution at the next close, a
   position is opened at the close of the last day of the previous month and
   closed at the close of the last day of the held month.
6. Send new target weights only when the set of coins that should be held
   differs from the set currently held. On other days make no change and let
   weights drift (our choice). From June to December, apart from the exit and
   entry days at the edges, the portfolio is entirely in cash.

Implementation notes
* The month comes from the decision date plus 2 calendar days, not from the
  price index, so no future data are needed.
* The set currently held is read from ctx.holdings. When it differs from the
  desired set, every coin gets its target again (25% or 0), so a coin that stays
  held is reset to 25%.
* A coin with no price on the decision date gets weight 0.
* Only the decision date's close is needed, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.25
LEAD_DAYS = 2
HELD_MONTHS = {
    "BTC-USD": (1, 2, 3),
    "MANA-USD": (1, 2),
    "XTZ-USD": (1, 2),
    "STX4847-USD": (1, 4, 5),
}


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "MANA-USD", "XTZ-USD", "STX4847-USD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = (ctx.date + pd.Timedelta(days=LEAD_DAYS)).month
        close = prices.iloc[-1]
        desired = {
            t for t in self.universe
            if month in HELD_MONTHS[t] and pd.notna(close[t])
        }
        if desired == set(ctx.holdings):
            return None
        return {t: (SLICE if t in desired else 0.0) for t in self.universe}
