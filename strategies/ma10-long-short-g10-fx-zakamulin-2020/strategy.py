"""10-month moving average long/short trend on G10 currency pairs.

Paper: Zakamulin, V. and Giner, J. (2020), "Trend following with momentum
versus moving averages: a tale of differences", Quantitative Finance.
doi:10.1080/14697688.2020.1716057

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, USD_JPY, USD_CAD, USD_CHF. Decide at
   the last session of each month.
2. For each pair, take the month-end prices (the last session's price of each
   month). Compute the simple average of the current month-end price and the 9
   preceding month-end prices (10 observations).
3. If the current month-end price is above that average, the pair's signal is
   +1 (long the pair as quoted). If it is below, the signal is -1 (short the
   pair). If equal, use the previous signal, or 0 on the first decision.
4. Each pair gets a weight of signal / 6, so gross exposure is 1.0 (100% of
   NAV) and net exposure varies between -1 and +1.
5. Positions are held until the next month-end. A pair with fewer than 10
   month-ends of history gets weight 0.

Implementation notes
* Month-end prices are the last price of each calendar month in the window;
  the decision date's price is the latest row, so it is the "current month-end
  price". (The engine's forced first decision is not a month-end; there the
  latest price stands in for it.)
* "Previous signal" is read from the sign of the current position in
  ctx.holdings (0 if the pair is not held), so no state is kept between calls.
* The signal uses spot prices only; the interest differential (carry) is not
  part of the signal. The engine credits/charges the rollover.
* lookback = 300 weekdays (about 14 months) always contains at least 10
  month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
N_PAIRS = 6


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "USD_JPY", "USD_CAD", "USD_CHF"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            series = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            month_end = series.groupby(series.index.to_period("M")).last()
            if len(month_end) < SMA_MONTHS:
                out[t] = 0.0
                continue
            current = float(month_end.iloc[-1])
            sma = float(month_end.iloc[-SMA_MONTHS:].mean())
            if current > sma:
                signal = 1.0
            elif current < sma:
                signal = -1.0
            else:
                held = float(ctx.holdings.get(t, 0.0))
                signal = 1.0 if held > 0 else (-1.0 if held < 0 else 0.0)
            out[t] = signal / N_PAIRS
        return out
