"""Customer-supplier industry cross-predictability (sector ETF proxy).

Paper: Menzly, L. and Ozbas, O. (2010), "Market Segmentation and
Cross-predictability of Returns", Journal of Finance 65(4), 1555-1580.
doi:10.1111/j.1540-6261.2010.01578.x

Rules (meta.json "rules"):
1. Link map (each sector's related supplier and customer sectors):
   XLB: XLI, XLY, XLP, XLE; XLE: XLB, XLI, XLU, XLY; XLI: XLB, XLE, XLK, XLY, XLU;
   XLY: XLB, XLK, XLI, XLP; XLP: XLB, XLY; XLV: XLK, XLP; XLK: XLI, XLY, XLV, XLF;
   XLU: XLE, XLI; XLF: XLK, XLY.
2. At each month-end, compute each ETF's return over the last month (month-end
   close divided by the previous month-end close, minus 1).
3. For each sector, the signal is the equal-weighted average of the last-month
   returns of its related sectors. The sector's own return is excluded.
4. Rank the 9 sectors by signal. Go long the top 3 at +1/6 each and short the
   bottom 3 at -1/6 each. Gross exposure is 1 and net is 0. The other 3 sectors
   get weight 0.
5. Hold until the next month-end, then recompute and rebalance.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest "month-end" row. (The engine's one forced
  initial decision is not a month-end; there the latest close stands in for it.)
* Ranking is by signal descending with ties broken by ticker name (ascending):
  the first 3 in that order are long, the last 3 short.
* If any needed price is missing (NaN or non-positive), the month is skipped:
  the strategy returns None and keeps its current positions unchanged.
* lookback = 60 sessions always spans the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LINKS: dict[str, list[str]] = {
    "XLB": ["XLI", "XLY", "XLP", "XLE"],
    "XLE": ["XLB", "XLI", "XLU", "XLY"],
    "XLI": ["XLB", "XLE", "XLK", "XLY", "XLU"],
    "XLY": ["XLB", "XLK", "XLI", "XLP"],
    "XLP": ["XLB", "XLY"],
    "XLV": ["XLK", "XLP"],
    "XLK": ["XLI", "XLY", "XLV", "XLF"],
    "XLU": ["XLE", "XLI"],
    "XLF": ["XLK", "XLY"],
}
N_SIDE = 3
LEG_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLI", "XLY", "XLP", "XLV", "XLK", "XLU", "XLF"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < 2:
            return None
        cur = month_end.iloc[-1]
        prev = month_end.iloc[-2]

        ret: dict[str, float] = {}
        for t in self.universe:
            c, p = float(cur[t]), float(prev[t])
            if not (math.isfinite(c) and math.isfinite(p)) or p <= 0.0 or c <= 0.0:
                return None  # skip the month: keep positions
            ret[t] = c / p - 1.0

        signal = {t: sum(ret[r] for r in LINKS[t]) / len(LINKS[t]) for t in self.universe}
        ranked = sorted(self.universe, key=lambda t: (-signal[t], t))

        out = {t: 0.0 for t in self.universe}
        for t in ranked[:N_SIDE]:
            out[t] = LEG_WEIGHT
        for t in ranked[-N_SIDE:]:
            out[t] = -LEG_WEIGHT
        return out
