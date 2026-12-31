"""VIX fair value from Dow overreaction counts.

Paper: Caporale, G. M. and Plastun, A. (2019), "On stock price overreactions:
frequency, seasonality and information content", Journal of Applied Economics
22(1), 602-621. doi:10.2139/ssrn.3198485

Rules (meta.json "rules"):
1. Each day, compute the Dow Jones Industrial Average (^DJI) log return:
   ln(today's close) minus ln(previous close).
2. A day is a positive overreaction if the log return is 0.01 or higher, and a
   negative overreaction if it is -0.01 or lower.
3. At the last session of each month, count all positive and negative
   overreaction days within that calendar month. Call the total OF.
4. Compute the implied VIX as 11.50 + 1.57 * OF. The two coefficients are fixed
   at the paper's estimates and are never re-estimated.
5. Compare the VIX (^VIX) close on that month-end session with the implied VIX.
   If the VIX is below it, the VIX is expected to rise (go long). If it is above
   it, the VIX is expected to fall (go short). If they are equal, hold nothing
   (our choice).
6. Set the VIXY weight to +1.0 when long or -1.0 when short (our choice),
   rebalance to it at each month-end and hold until the next. ^DJI and ^VIX
   always have weight 0.

Implementation notes
* Returns are computed on the ^DJI series after dropping missing values, and
  those dated in the decision date's calendar month are counted. The month's
  first return uses the last close of the previous month.
* No change (None) if ^DJI or ^VIX is missing on the decision date, or if the
  window holds no ^DJI close from before the current month.
* The engine's forced initial decision may not fall on a month-end; there the
  count covers the month up to the decision date.
* The VIX and the implied VIX are compared at two decimals (the precision the
  VIX is quoted at), so that "equal" is not lost to floating-point noise.
* lookback = 40 sessions covers a full month plus the previous close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

THRESHOLD = 0.01
INTERCEPT = 11.50
SLOPE = 1.57
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["VIXY", "^DJI", "^VIX"]
    rebalance = "M"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = prices.iloc[-1]
        if pd.isna(today["^DJI"]) or pd.isna(today["^VIX"]):
            return None

        dji = prices["^DJI"].dropna()
        month = prices.index[-1].to_period("M")
        months = dji.index.to_period("M")
        if not (months < month).any():
            return None

        log_returns = np.log(dji).diff()
        in_month = log_returns[months == month]
        count = int(((in_month >= THRESHOLD) | (in_month <= -THRESHOLD)).sum())

        implied_vix = round(INTERCEPT + SLOPE * count, 2)
        vix = round(float(today["^VIX"]), 2)
        if vix < implied_vix:
            position = POSITION
        elif vix > implied_vix:
            position = -POSITION
        else:
            position = 0.0
        return {"VIXY": position, "^DJI": 0.0, "^VIX": 0.0}
