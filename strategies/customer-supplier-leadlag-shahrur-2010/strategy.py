"""Customer-to-supplier industry lead-lag (sector ETFs).

Paper: Shahrur, H., Becker, Y. L. and Rosenfeld, D. (2010), "Return
Predictability along the Supply Chain: The International Evidence",
Financial Analysts Journal 66(3). doi:10.2469/faj.v66.n3.8

Rules (meta.json "rules"):
1. Suppliers are XLB, XLE, XLK and XLI. Each has a fixed customer set:
   XLB <- {XLY, XLI}; XLE <- {XLU, XLI, XLB}; XLK <- {XLF, XLV, XLI};
   XLI <- {XLY, XLV}.
2. At each month-end, compute each sector ETF's total return over the last
   month, using the adjusted close at this month-end against the previous
   month-end.
3. For each supplier, the customer signal is the equal-weighted average of its
   customers' one-month returns.
4. Rank the four suppliers by customer signal. Go long the top 2 at +25% each
   and short the bottom 2 at -25% each. Gross exposure is 100%.
5. Hold until the next month-end, then recompute. Orders execute at the next
   session's close under the engine's standard timing.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the last row, so it is "this month-end"; the
  previous calendar month's last close is "the previous month-end". (The
  engine's one forced initial decision is not a month-end; there the latest
  close stands in for this month-end.)
* Only the four suppliers get nonzero weights; XLY, XLV, XLF and XLU are used
  for the signal only and always get weight 0.
* If any needed price is missing (NaN or non-positive), the month is skipped:
  the strategy returns None and keeps its current positions.
* Ties in the customer signal are broken deterministically by ticker name
  (alphabetical order ranks first).
* lookback = 70 sessions always contains the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

CUSTOMERS: dict[str, list[str]] = {
    "XLB": ["XLY", "XLI"],
    "XLE": ["XLU", "XLI", "XLB"],
    "XLK": ["XLF", "XLV", "XLI"],
    "XLI": ["XLY", "XLV"],
}
N_SIDE = 2
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLK", "XLI", "XLY", "XLV", "XLF", "XLU"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < 2:
            return None
        current = month_end.iloc[-1]
        previous = month_end.iloc[-2]

        signal: dict[str, float] = {}
        for supplier, customers in CUSTOMERS.items():
            rets = []
            for c in customers:
                now, before = float(current[c]), float(previous[c])
                if not (math.isfinite(now) and math.isfinite(before)) or now <= 0.0 or before <= 0.0:
                    return None
                rets.append(now / before - 1.0)
            signal[supplier] = sum(rets) / len(rets)

        ranked = sorted(signal, key=lambda t: (-signal[t], t))
        out = {t: 0.0 for t in self.universe}
        for t in ranked[:N_SIDE]:
            out[t] = LEG_WEIGHT
        for t in ranked[-N_SIDE:]:
            out[t] = -LEG_WEIGHT
        return out
