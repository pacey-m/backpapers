"""Global Equities Momentum (Dual Momentum, GEM).

Paper: Antonacci, G. (2014), "Dual Momentum Investing: An Innovative Strategy
for Higher Returns with Lower Risk", McGraw-Hill.

Rules (meta.json "rules"):
1. Decide once per month on the last session of the month. Targets are executed
   by the engine at the next session's close.
2. For each of SPY, VEU and BIL, compute the 12-month total return as adjusted
   close at this month-end divided by adjusted close at the month-end 12 months
   earlier, minus 1. The month-end price is the last available close of the month.
3. If SPY's 12-month return is greater than BIL's 12-month return (absolute
   momentum), compare SPY and VEU. Hold 100% in whichever has the higher
   12-month return (relative momentum).
4. Otherwise (SPY's 12-month return is at most BIL's), hold 100% in AGG.
5. BIL is signal-only and always has weight 0. There is never any short position
   or leverage. The portfolio is always fully invested in exactly one ETF.
6. Expected time out of equities: roughly 15-25% of months, when it is in AGG.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest "month-end" row, and the month-end 12
  months earlier is the 13th row from the end. (The engine's forced initial
  decision is not a month-end; there the latest close stands in for it.)
* lookback = 300 sessions (about 14 months) always holds at least 13 month-ends.
* If BIL's 12-month return cannot be computed, it is treated as 0 (per the
  extraction notes).
* Ambiguity: an exact tie between SPY and VEU is resolved in favour of SPY.
  If SPY's or VEU's return cannot be computed (should not happen), the equity
  test is treated as failed / VEU is skipped, respectively.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS = 12


def _ret(month_end: pd.DataFrame, ticker: str) -> float:
    if len(month_end) < MONTHS + 1:
        return float("nan")
    now = float(month_end[ticker].iloc[-1])
    then = float(month_end[ticker].iloc[-(MONTHS + 1)])
    if not (math.isfinite(now) and math.isfinite(then)) or then <= 0.0:
        return float("nan")
    return now / then - 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "VEU", "AGG", "BIL"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        spy = _ret(month_end, "SPY")
        veu = _ret(month_end, "VEU")
        bil = _ret(month_end, "BIL")
        if not math.isfinite(bil):
            bil = 0.0

        out = {t: 0.0 for t in self.universe}
        if math.isfinite(spy) and spy > bil:
            pick = "VEU" if (math.isfinite(veu) and veu > spy) else "SPY"
        else:
            pick = "AGG"
        out[pick] = 1.0
        return out
