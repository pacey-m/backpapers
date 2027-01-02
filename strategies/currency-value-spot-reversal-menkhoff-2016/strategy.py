"""Currency value: five-year spot reversal rank portfolio (G10).

Paper: Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2017),
"Currency Value", The Review of Financial Studies 30(2), 416-441.
doi:10.1093/rfs/hhw067

Rules (meta.json "rules"):
1. The cross-section is nine foreign currencies against the US dollar: EUR, GBP,
   AUD, NZD, JPY, CHF, CAD, NOK and SEK. The dollar itself is not ranked.
2. Portfolios are formed only at quarter-ends (the last session of March, June,
   September and December) and held unchanged until the next quarter-end. At
   other month-ends nothing is traded.
3. At each formation date, express each currency as US dollars per unit of
   foreign currency (invert the USD_XXX pairs). The signal is minus the change in
   the log of this rate between the quarter-end five years (20 quarters) earlier
   and the current quarter-end, with no skipped period. A larger signal means a
   larger five-year depreciation.
4. Rank the signals in ascending order (ties get the average rank, our choice).
   Each currency's weight is proportional to its rank minus the average rank,
   scaled so that long positions total 100% of NAV and short positions total
   100%. With nine currencies the weights run from -40% to +40% in steps of 10%.
   A long currency position is a long XXX_USD pair or a short USD_XXX pair. No
   filter, stop or volatility scaling is applied.

Implementation notes
* The past rate is the last observation on or before the end of the same calendar
  month five years (60 months) before the formation month.
* A formation date is a month-end in March, June, September or December. If
  nothing is held on any other decision date (the engine's forced first
  decision), the portfolio is formed from the latest completed quarter-end.
* A pair without data is left out and the remaining ones are ranked.
* Weights are shrunk by one part in a billion so that floating-point rounding
  cannot push gross exposure above the limit of 2.
* lookback = 1400 weekdays covers five years plus up to one more quarter.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_MONTHS = 60
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 1400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        quarter_end = ctx.is_month_end and ctx.date.month % 3 == 0
        if not quarter_end and ctx.holdings:
            return None

        # Months back to the latest completed quarter-end (0 on a formation date).
        back = 0 if quarter_end else (ctx.date.month - 1) % 3 + 1
        formation = ctx.date.to_period("M") - back
        months = prices.index.to_period("M")
        current = prices[months <= formation]
        past = prices[months <= formation - SIGNAL_MONTHS]
        target = {pair: 0.0 for pair in self.universe}
        if current.empty or past.empty:
            return target

        # +1 if a long pair is long the foreign currency, -1 for USD_XXX pairs.
        side = pd.Series({pair: -1.0 if pair.startswith("USD_") else 1.0 for pair in self.universe})
        change = np.log(current.ffill().iloc[-1]) - np.log(past.ffill().iloc[-1])
        signal = (-side * change[self.universe]).dropna()

        deviation = signal.rank(method="average") - signal.rank(method="average").mean()
        long_total = float(deviation[deviation > 0].sum())
        if long_total <= 0.0:
            return target

        for pair, value in deviation.items():
            target[pair] = float(side[pair] * value / long_total * ROUNDING_GUARD)
        return target
