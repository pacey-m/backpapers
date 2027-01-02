"""Golden cross on nine G10 currencies.

Paper: Brosenbauer, F. and Salmeyer, P. (2026), "A Profitable Backtest That
Fails: Testing the Golden Cross on Nine G10 Currencies with Criteria Fixed in
Advance", Zenodo. doi:10.5281/zenodo.25795904

Rules (meta.json "rules"):
1. Trade nine currencies against the US dollar: EUR, JPY, GBP, CHF, AUD, NZD,
   CAD, SEK and NOK. Every price series is expressed as US dollars per unit of
   the foreign currency, so USD_JPY, USD_CHF, USD_CAD, USD_SEK and USD_NOK are
   inverted (1 / rate) before any calculation.
2. Every day, compute for each currency the simple average of the last 50 daily
   rates and of the last 200 daily rates (in dollars per unit, current day
   included).
3. When the 50-day average crosses above the 200-day average (golden cross), go
   long the foreign currency against the dollar and stay long until the opposite
   cross.
4. When the 50-day average crosses below the 200-day average (death cross), go
   short the foreign currency against the dollar and stay short until the next
   golden cross.
5. A currency takes a position only from a real cross that happened after both
   averages first existed. The paper's data start in 1999, so by 2018 every
   currency has had such a cross, and the position equals the side of the latest
   cross: long if the 50-day average is above the 200-day average, short if below
   (unchanged if exactly equal).
6. Each currency gets a position of one ninth of NAV (+1/9 long, -1/9 short in
   the foreign currency; for the five USD-base pairs the weight on the pair has
   the opposite sign). Positions are reset only on days when at least one
   currency changes side (our choice); on other days nothing is traded.
7. A new signal is executed at the next day's rate, closing the old position and
   opening the opposite one.

Implementation notes
* The side is derived from the price window alone: sign(SMA50 - SMA200), and on
  an exact tie the side of the last earlier day in the window where the two
  differed.
* A currency "changes side" when its side on the decision date differs from its
  side on the previous session. On such a day all nine weights are reset. They
  are also set when nothing is held yet (the first decision).
* Missing prices are dropped per pair before averaging. A pair with fewer than
  200 observations gets zero weight.
* Next-day execution (rule 7) is handled by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 50
SLOW = 200
SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF", "AUD_USD",
        "NZD_USD", "USD_CAD", "USD_SEK", "USD_NOK",
    ]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target: dict[str, float] = {}
        changed = False
        for pair in self.universe:
            usd_base = pair.startswith("USD_")
            rate = prices[pair].dropna()
            if usd_base:
                rate = 1.0 / rate  # dollars per unit of the foreign currency

            gap = rate.rolling(SLOW).mean()
            gap = rate.rolling(FAST).mean() - gap
            # +1 long the foreign currency, -1 short; ties keep the earlier side.
            side = np.sign(gap).replace(0.0, np.nan).reindex(prices.index).ffill().fillna(0.0)

            latest = float(side.iloc[-1])
            if latest != float(side.iloc[-2]):
                changed = True
            direction = -1.0 if usd_base else 1.0
            target[pair] = direction * latest * SLICE

        if changed or not ctx.holdings:
            return target
        return None
