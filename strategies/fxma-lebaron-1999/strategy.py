"""Moving-average trading rule on the euro and yen.

Paper: LeBaron, B. D. (1999), "Technical trading rule profitability and foreign
exchange intervention", Journal of International Economics 49(1), 125-143.
doi:10.1016/s0022-1996(98)00061-0

Rules (meta.json "rules"):
1. Trade two currencies against the US dollar, the euro and the yen, each with
   a fixed slice of 50% of NAV (gross exposure 100%).
2. Each day, express both as the dollar price of one unit of foreign currency:
   the euro price is the EUR_USD close; the yen price is 1 divided by the
   USD_JPY close.
3. For each currency, compute the simple moving average of that dollar price
   over the last 150 sessions (weekdays), including the decision day's close.
4. If the decision day's dollar price is above its moving average, be long the
   foreign currency with 50% of NAV; if it is below, be short it with 50% of
   NAV; if it is exactly equal, hold nothing in that slice.
5. In engine weights: the EUR_USD weight is +0.5 when long the euro and -0.5
   when short it. The USD_JPY weight is -0.5 when long the yen and +0.5 when
   short it.
6. Evaluate the signal every session and set the target weights to these
   values. There is no band, stop-loss or volatility scaling. The strategy is
   normally always in the market in both currencies.
7. The interest-rate difference between the two currencies is earned or paid on
   each position, but it does not enter the signal.

Implementation notes
* The yen average is the mean of the daily 1/USD_JPY values, not 1 over the
  mean USD_JPY close.
* Missing values are dropped pair by pair before taking the last 150
  observations; the latest available one is compared with the average. A pair
  with fewer than 150 observations gets zero weight.
* Target weights are returned every session, so drifted positions are reset to
  50% of NAV (rule 6).
* Carry is applied by the engine and is not used here (rule 7).
* lookback = 170 sessions leaves a small margin over the 150 needed in case of
  missing values.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_SESSIONS = 150
SLICE = 0.5

# Engine weight of each pair when LONG the foreign currency. USD_JPY is quoted
# as yen per dollar, so being long the yen means a negative weight.
LONG_FOREIGN_WEIGHT = {"EUR_USD": SLICE, "USD_JPY": -SLICE}
# Pairs whose close must be inverted to give dollars per unit of foreign currency.
INVERTED = {"USD_JPY"}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_JPY"]
    rebalance = "D"
    lookback = 170

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for pair in self.universe:
            close = prices[pair].dropna()
            if len(close) < SMA_SESSIONS:
                targets[pair] = 0.0
                continue

            dollar_price = 1.0 / close if pair in INVERTED else close
            window = dollar_price.iloc[-SMA_SESSIONS:]
            latest = float(window.iloc[-1])
            average = float(window.mean())

            if latest > average:
                targets[pair] = LONG_FOREIGN_WEIGHT[pair]
            elif latest < average:
                targets[pair] = -LONG_FOREIGN_WEIGHT[pair]
            else:
                targets[pair] = 0.0
        return targets
