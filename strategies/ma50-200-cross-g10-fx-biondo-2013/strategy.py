"""50/200-day SMA crossover long/short on G10 currency pairs.

Paper: Biondo, A. E., Pluchino, A., Rapisarda, A. and Helbing, D. (2013),
"Are Random Trading Strategies More Successful than Technical Ones?",
PLoS ONE. doi:10.1371/journal.pone.0068344

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, USD_JPY, AUD_USD, USD_CAD, USD_CHF. Decide each
   weekday session.
2. For each pair compute the 50-weekday and the 200-weekday simple moving
   average of the daily close, including the current day.
3. If the 50-day SMA is above the 200-day SMA, the pair's signal is +1 (long);
   if below, -1 (short). If fewer than 200 observations are available, the
   weight is 0.
4. Each pair gets weight signal/6, so gross exposure is at most 1 and the sum
   of absolute weights never exceeds 1.
5. Weights are updated daily; the position changes only when a crossover flips
   the sign. The engine adds the interest rate differential (carry)
   automatically.

Implementation notes
* Rule 5 is read as: a pair is traded only when its target sign differs from
  the sign of the position held (ctx.holdings). Otherwise the position is kept
  (value None) and drifts with its price, so no daily re-balancing costs are
  paid. When no pair changes, the method returns None.
* When a pair's signal changes, it is set to exactly signal/6.
* If the two SMAs are exactly equal (neither above nor below), the signal is
  taken as 0 (flat); this is practically never hit.
* lookback = 200 weekdays, the length of the long SMA.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["EUR_USD", "GBP_USD", "USD_JPY", "AUD_USD", "USD_CAD", "USD_CHF"]
SHORT_WINDOW = 50
LONG_WINDOW = 200
SLICE = 1.0 / len(UNIVERSE)


def _sign(x: float) -> int:
    if x > 0.0:
        return 1
    if x < 0.0:
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "D"
    lookback = LONG_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            series = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            if len(series) < LONG_WINDOW:
                signal = 0
            else:
                sma_short = float(series.iloc[-SHORT_WINDOW:].mean())
                sma_long = float(series.iloc[-LONG_WINDOW:].mean())
                signal = _sign(sma_short - sma_long)
            held = _sign(float(ctx.holdings.get(t, 0.0)))
            if signal == held:
                out[t] = None
            else:
                out[t] = float(signal) * SLICE
                changed = True
        return out if changed else None
