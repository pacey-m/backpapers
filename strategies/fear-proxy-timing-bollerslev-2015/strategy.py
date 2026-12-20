"""Left-tail fear proxy market timing (VIX x SKEW).

Paper: Bollerslev, T., Todorov, V. and Xu, L. (2015), "Tail risk premia and
return predictability", Journal of Financial Economics 118(1), 113-134.
doi:10.1016/j.jfineco.2015.02.010

Rules (meta.json "rules"):
1. At each month-end, compute for each of the last 500 sessions the proxy
   P = (VIX/100)^2 * (SKEW - 100) / 10, using that day's closes of ^VIX and ^SKEW.
2. Define the signal S as the average of P over the last 21 sessions, ending on
   the decision date.
3. Define the threshold T as the median of the 21-session rolling average of P
   over the previous 500 sessions. Skip any day where VIX or SKEW is missing.
4. If S > T, set SPY weight to +1.0 for the next month. Otherwise set SPY weight
   to 0 (cash).
5. Expected to be out of the market roughly half the time.
6. The ^VIX and ^SKEW weights are always 0. Rebalance monthly on the last
   session of each month.

Implementation notes
* P is computed for every session in the window. Days where ^VIX or ^SKEW is
  missing (NaN) are dropped before averaging, so "21 sessions" means 21
  sessions with both values.
* S is the latest value of the 21-session rolling mean of P (ending on the
  decision date).
* Ambiguity: "the previous 500 sessions" is read as the 500 rolling-average
  values ending on and including the decision date (simplest reading; S is
  then one of the values whose median gives T).
* That needs 520 valid sessions of P. lookback = 540 leaves some slack for
  dropped days. If fewer than 500 rolling values are available, S or T cannot
  be computed and the strategy holds cash.
* The engine's forced first decision (not a month-end) uses the same rule.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

AVG_WINDOW = 21
THRESHOLD_WINDOW = 500
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX", "^SKEW"]
    rebalance = "M"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0, "^VIX": 0.0, "^SKEW": 0.0}

        vix = prices["^VIX"]
        skew = prices["^SKEW"]
        proxy = ((vix / 100.0) ** 2 * (skew - 100.0) / 10.0).dropna()

        rolling = proxy.rolling(AVG_WINDOW).mean().dropna()
        if len(rolling) < THRESHOLD_WINDOW:
            return flat
        # The decision date must itself have a valid proxy for S to end on it.
        if proxy.index[-1] != prices.index[-1]:
            return flat

        signal = float(rolling.iloc[-1])
        threshold = float(rolling.iloc[-THRESHOLD_WINDOW:].median())
        if not (pd.notna(signal) and pd.notna(threshold)):
            return flat

        spy_weight = LONG_WEIGHT if signal > threshold else 0.0
        return {"SPY": spy_weight, "^VIX": 0.0, "^SKEW": 0.0}
