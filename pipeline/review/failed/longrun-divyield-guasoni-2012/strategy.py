"""Long-horizon dividend-yield market timing.

Paper: Guasoni, P. and Robertson, S. (2012), "Portfolios and risk premia for the
long run", The Annals of Applied Probability 22(1), 239-284.
doi:10.1214/11-aap767

Rules (meta.json "rules"):
1. At each month-end, using only data up to and including that date, compute for
   every session t in the available history that has a session 252 sessions
   earlier the trailing one-year dividend yield
   d(t) = (TR(t) / TR(t-252)) / (PX(t) / PX(t-252)) - 1, where TR is the
   ^SP500TR close and PX is the ^GSPC close.
2. Let x(t) = ln d(t), skipping any session where d(t) is not positive or an
   input price is missing.
3. Standardise the latest value: z = (x(latest) - mean of x) / standard
   deviation of x (sample standard deviation, n-1), taken over all valid x
   values in the history window, including the latest. If there are fewer than
   252 valid values or the standard deviation is zero, hold no position.
4. Set the SPY weight to w = 1.042 + 0.682 * z. This is the long-run optimal
   portfolio for relative risk aversion 5 under the paper's monthly calibration
   (correlation -0.935, volatility 4.36%, mean price of risk 0.0788, kappa
   0.8944, mean reversion 0.0226), with the state variable equal to z divided by
   the square root of 2 * 0.0226.
5. Clip w to the range from -2 to +2. A negative w is a short SPY position and a
   weight above 1 is leveraged.
6. ^SP500TR and ^GSPC always have weight 0. Rebalance SPY to w at every
   month-end; capital not used stays in cash.
7. The position turns short only when z is below about -1.53, which is expected
   to happen a small part of the time (roughly a tenth). The rest of the time it
   is long with a size that varies widely.

Implementation notes
* The two index series are first aligned on the sessions where both have a
  close, so the 252-row shift counts common sessions.
* "Latest value" is the most recent valid x. If the decision date lacks either
  index (or its d is not positive), the most recent valid earlier session is
  used.
* "Available history" is the engine window. lookback = 700 sessions gives about
  448 yield values (700 - 252).
* Rule 7 only describes the expected behaviour and needs no code.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
TOTAL_RETURN = "^SP500TR"
PRICE = "^GSPC"
YIELD_WINDOW = 252
MIN_VALUES = 252
INTERCEPT = 1.042
SLOPE = 0.682
MAX_ABS_WEIGHT = 2.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^SP500TR", "^GSPC"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {TRADED: 0.0, TOTAL_RETURN: 0.0, PRICE: 0.0}

        levels = prices[[TOTAL_RETURN, PRICE]].dropna()
        growth = levels / levels.shift(YIELD_WINDOW)
        div_yield = growth[TOTAL_RETURN] / growth[PRICE] - 1.0
        # NaN (no session 252 rows earlier) and non-positive yields are both dropped.
        x = np.log(div_yield[div_yield > 0.0])
        if len(x) < MIN_VALUES:
            return flat

        std = float(x.std(ddof=1))
        if not np.isfinite(std) or std <= 0.0:
            return flat

        z = (float(x.iloc[-1]) - float(x.mean())) / std
        weight = INTERCEPT + SLOPE * z
        if not np.isfinite(weight):
            return flat

        flat[TRADED] = float(min(max(weight, -MAX_ABS_WEIGHT), MAX_ABS_WEIGHT))
        return flat
