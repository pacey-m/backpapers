"""Learning-induced momentum and long-horizon mean reversion on the S&P 500.

Paper: Adam, K., Marcet, A. and Nicolini, J. P. (2016), "Stock Market
Volatility and Learning", The Journal of Finance. doi:10.1111/jofi.12364
(The paper is a theoretical model; this rule is a proxy for its momentum and
mean-reversion implications, see meta.json "replication".)

Rules (meta.json "rules"):
1. At each month-end, using SPY adjusted closes, compute
   r12 = close / close 252 sessions earlier - 1 and
   r36 = close / close 630 sessions earlier - 1.
2. If r36 > +60% (stretched run-up): target weight 0 (flat).
3. Else if r36 < -20% (deep long-horizon decline): target weight +1.0
   (mean-reversion buy), regardless of r12.
4. Else if r12 > 0: target weight +1.0; if r12 <= 0: target weight -0.5
   (short, momentum).
5. Remaining capital is held in cash earning nothing. Hold the weight until
   the next month-end.
6. Expected to be out of the long position (flat or short) roughly a third of
   the time or more, mostly through negative-trend months.

Implementation notes
* "close N sessions earlier" is the row N positions before the last row of
  ``prices``, so r36 needs at least 631 rows. With fewer rows (or a missing or
  non-positive price) the target weight is 0, as the extraction notes specify.
* lookback = 700 sessions covers the 631 rows needed.
* Rule 6 is an expectation about the outcome, not a trading rule; nothing in
  the code implements it.
* The engine's one forced initial decision is not a month-end; the latest
  close stands in for the month-end close there.
* Weights are sent at every month-end (rebalance "M"), so the position is
  reset to its target each month; the engine executes at the next close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_LAG = 252
LONG_LAG = 630
STRETCH_UP = 0.60
DEEP_DOWN = -0.20
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices["SPY"]
        if len(close) < LONG_LAG + 1:
            return {"SPY": 0.0}
        now = float(close.iloc[-1])
        past12 = float(close.iloc[-1 - SHORT_LAG])
        past36 = float(close.iloc[-1 - LONG_LAG])
        values = (now, past12, past36)
        if any((not math.isfinite(v)) or v <= 0.0 for v in values):
            return {"SPY": 0.0}

        r12 = now / past12 - 1.0
        r36 = now / past36 - 1.0

        if r36 > STRETCH_UP:
            w = 0.0
        elif r36 < DEEP_DOWN:
            w = LONG_WEIGHT
        elif r12 > 0.0:
            w = LONG_WEIGHT
        else:
            w = SHORT_WEIGHT
        return {"SPY": float(w)}
