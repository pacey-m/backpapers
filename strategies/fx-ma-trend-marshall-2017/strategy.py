"""200-day moving average trend rule on G10 currency pairs.

Paper: Marshall, B. R., Nguyen, N. H. and Visaltanachoti, N. (2017), "Time series
momentum and moving average trading rules", Quantitative Finance.
doi:10.1080/14697688.2016.1205209

Rules (meta.json "rules"):
1. The universe is EUR_USD, GBP_USD, USD_JPY, AUD_USD, USD_CAD, USD_CHF and
   NZD_USD. Long a pair means long its first (base) currency against its second
   (quote) currency.
2. Decide on the last session of each week, using daily closes up to and
   including that day.
3. For each pair, compute the simple moving average of its last 200 weekday
   closes, including the decision day's close.
4. If the pair's close is above its moving average, set its weight to +1/7 of
   NAV (long). If the close is below the average, set its weight to -1/7
   (short). If they are exactly equal, set the weight to 0.
5. The signal uses the exchange rate only; interest-rate differentials do not
   enter it.
6. A pair with fewer than 200 closes available gets weight 0, and its share is
   not redistributed to the other pairs.
7. Gross exposure is therefore at most 100% of NAV, with no volatility scaling
   and no extra leverage. All weights are reset to these targets at each weekly
   rebalance.

Implementation notes
* Each pair's average uses its own non-missing closes: NaNs are dropped, then
  the last 200 values up to the decision date are taken. If the decision date's
  close is missing, the latest available close stands in for it.
* lookback = 260 weekdays leaves room for missing values above the 200 needed.
* All seven pairs get a weight at every decision, including the engine's forced
  first decision (which need not fall at a week end).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 200
SLICE = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "USD_JPY",
        "AUD_USD",
        "USD_CAD",
        "USD_CHF",
        "NZD_USD",
    ]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for pair in self.universe:
            closes = prices[pair].dropna()
            if len(closes) < SMA_DAYS:
                targets[pair] = 0.0
                continue
            window = closes.iloc[-SMA_DAYS:]
            close = float(window.iloc[-1])
            average = float(window.mean())
            if close > average:
                targets[pair] = SLICE
            elif close < average:
                targets[pair] = -SLICE
            else:
                targets[pair] = 0.0
        return targets
