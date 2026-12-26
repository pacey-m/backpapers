"""G10 one-month currency momentum.

Paper: Berge, T. J., Jordà, Ò. and Taylor, A. M. (2011), "Currency Carry
Trades", NBER International Seminar on Macroeconomics. doi:10.1086/658309

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD,
   USD_NOK and USD_SEK.
2. Decide on the last session of each month.
3. For each pair, compute its one-month price change: the close on the decision
   date divided by the close on the last session of the previous calendar month,
   minus 1. Only the spot price is used; interest-rate differences do not enter
   the signal.
4. If the pair's change is positive, set its weight to +1/9. If it is negative,
   set its weight to -1/9. For pairs quoted with USD as the base, this is the
   same as buying the foreign currency when it rose against the dollar and
   selling it when it fell.
5. If the change is exactly zero, or either price is missing, set that pair's
   weight to 0. The other pairs keep 1/9 each, with no rescaling.
6. Gross exposure is therefore at most 1. The net dollar exposure varies with the
   number of currencies that rose or fell. Hold the positions until the next
   month-end decision.

Implementation notes
* The previous month-end close is the last row of the window whose calendar month
  precedes that of the decision date (not a fixed count of sessions). If there is
  no such row, or its price or the decision date's price is missing, the pair
  gets weight 0.
* Weights are in pair terms, so USD-base pairs need no sign flip.
* The engine's one forced initial decision is not a month-end; there the latest
  close is compared with the previous month's last close.
* lookback = 30 weekdays always reaches back to the previous month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIR_WEIGHT = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}
        earlier = prices[prices.index.to_period("M") < ctx.date.to_period("M")]
        if earlier.empty:
            return target

        previous = earlier.iloc[-1]
        current = prices.iloc[-1]
        for pair in self.universe:
            if pd.isna(current[pair]) or pd.isna(previous[pair]):
                continue
            change = float(current[pair] / previous[pair] - 1.0)
            if change > 0.0:
                target[pair] = PAIR_WEIGHT
            elif change < 0.0:
                target[pair] = -PAIR_WEIGHT
        return target
