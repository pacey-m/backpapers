"""G10 carry with a dollar-unwind filter.

Paper: McKinnon, R. I., Lee, B. and Wang, Y. D. (2010), "The Global Credit
Crisis and China's Exchange Rate", The Singapore Economic Review.
doi:10.1142/s0217590810003705

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD,
   USD_NOK, USD_SEK. Decide on the last session of each week.
2. For each pair, read the annual interest-rate difference earned by being long
   the pair (base rate minus quote rate). Target sign = +1 if it is positive,
   -1 if it is negative.
3. Compute the dollar-unwind indicator: for each pair take the 20-session log
   return in the direction of dollar strength (the negative of the return for
   pairs quoted USD-last, the plain return for pairs with USD first). Average
   the nine values.
4. If the average is above +2.0%, the dollar is rallying sharply: set all
   weights to 0 (flat) until the next weekly decision.
5. Otherwise weight each pair as sign / 9, so gross exposure is 1.0.
6. Expect the filter to put the strategy flat roughly 10-15% of the time.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), exactly the rate difference earned
  by being long the pair, so sign = sign(ctx.carry[pair]).
* A carry difference of exactly zero gives sign 0 (no position in that pair);
  the rules do not cover this case, and zero is the simplest reading.
* If ctx.carry lacks any pair, or there are fewer than 21 prices (20 returns)
  or a non-positive/NaN price in the window, the strategy is flat (the
  indicator needs all nine pairs).
* The 20-session log return is ln(close_t / close_{t-20}) on forex weekday
  sessions.
* lookback = 30 weekdays (21 needed).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
WINDOW = 20
THRESHOLD = 0.02
N_PAIRS = len(PAIRS)


class Strategy(BaseStrategy):
    universe = PAIRS
    rebalance = "W"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {p: 0.0 for p in self.universe}
        if len(prices) < WINDOW + 1:
            return flat
        if any(p not in ctx.carry for p in self.universe):
            return flat

        now = prices.iloc[-1]
        then = prices.iloc[-(WINDOW + 1)]
        strength = []
        for p in self.universe:
            a, b = float(now[p]), float(then[p])
            if not (np.isfinite(a) and np.isfinite(b)) or a <= 0.0 or b <= 0.0:
                return flat
            r = float(np.log(a / b))
            strength.append(r if p.startswith("USD_") else -r)
        dollar_move = sum(strength) / N_PAIRS
        if dollar_move > THRESHOLD:
            return flat

        out: dict[str, float] = {}
        for p in self.universe:
            c = float(ctx.carry[p])
            if not np.isfinite(c) or c == 0.0:
                out[p] = 0.0
            else:
                out[p] = (1.0 if c > 0.0 else -1.0) / N_PAIRS
        return out
