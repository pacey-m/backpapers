"""Halloween effect ("Sell in May and go away") across country stock markets.

Paper: Bouman, S. and Jacobsen, B. (2002), "The Halloween Indicator, 'Sell in
May and Go Away': Another Puzzle", American Economic Review 92(5), 1618-1635.
doi:10.1257/000282802762024683

Rules (meta.json "rules"):
1. Universe: the 34 country equity ETFs listed in the instruments.
2. Decide on the last trading session of each month; the trade is executed at
   the next session's close.
3. If the decision date falls in October, November, December, January, February
   or March (so the coming month is in November to April), give each ETF that
   has a price on the decision date a weight of 1/N, where N is the number of
   such ETFs, for a total of 100% of NAV.
4. If the decision date falls in April, May, June, July, August or September
   (so the coming month is in May to October), set every weight to zero and hold
   cash, which earns nothing.
5. Weights are reset to equal at every month-end during the invested season.
   There is no leverage and no short position.
6. The strategy is expected to be out of the market about half of the time (six
   months a year).

Implementation notes
* Only the calendar month of the decision date sets the season. The engine's one
  forced initial decision (two sessions before OOS_START, not a month-end)
  follows the same rule.
* An ETF is available if its close on the decision date is not NaN. No price
  history is needed, so lookback = 1.
* Rule 6 describes the outcome of rules 3 and 4 and needs no code of its own.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

INVESTED_DECISION_MONTHS = (10, 11, 12, 1, 2, 3)


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWC", "EWU", "EWG", "EWQ", "EWI", "EWP", "EWN", "EWK", "EWO",
        "EWD", "EWL", "EDEN", "EFNL", "ENOR", "EIRL", "GREK", "EWJ", "EWH",
        "EWS", "EWA", "ENZL", "EWZ", "EWW", "ECH", "ARGT", "EZA", "EWY",
        "EWT", "EWM", "THD", "EIDO", "EPHE", "TUR",
    ]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        if ctx.date.month not in INVESTED_DECISION_MONTHS:
            return target

        close = prices.iloc[-1]
        available = [ticker for ticker in self.universe if pd.notna(close[ticker])]
        for ticker in available:
            target[ticker] = 1.0 / len(available)
        return target
