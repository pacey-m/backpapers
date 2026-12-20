"""Long April, short December diversified ETF basket.

Paper: Alves, C. F. F. and Reis, D. A. de C. (2019), "Exposition of evidence
for idiosyncratic versus induced seasonality in ETF performance", Applied
Economics Letters. doi:10.1080/13504851.2019.1606397

Rules (meta.json "rules"):
1. Universe: the 23 listed ETFs, equal weighted within the basket.
2. Decide at each month-end session (last session of the month); trades fill
   at the next session's close.
3. If the next calendar month is April (decision at the end of March), set each
   ETF weight to +1/23 (total +100% long).
4. If the next calendar month is December (decision at the end of November),
   set each ETF weight to -1/23 (total -100% short).
5. At the end of April and the end of December, set all weights to 0 (cash).
   In all other months, hold all weights at 0.
6. No leverage beyond 100% gross; cash earns nothing.

Implementation notes
* The engine calls ``weights`` on month-end sessions (rebalance "M"), so the
  "next calendar month" is the month after ``ctx.date``.
* The engine's one forced initial decision (two sessions before OOS_START, late
  December) is not a month-end. Only month-ends are decision dates in the rules,
  so on any non-month-end call the strategy simply holds cash (all weights 0).
* The engine guarantees no missing prices; as a safeguard (per the extraction
  notes), an ETF without a finite latest close is skipped and the equal weights
  are renormalised over the ETFs that have one (1/n each, gross still 100%).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_MONTH = 4    # April
SHORT_MONTH = 12  # December
GROSS = 1.0


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ", "TLT", "IEF", "LQD", "HYG",
        "GLD", "SLV", "DBC", "USO", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP",
        "XLU", "XLV", "XLY",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if not ctx.is_month_end:
            return flat

        next_month = ctx.date.month % 12 + 1
        if next_month == LONG_MONTH:
            sign = 1.0
        elif next_month == SHORT_MONTH:
            sign = -1.0
        else:
            return flat

        last = prices.iloc[-1]
        available = [
            t for t in self.universe
            if t in last.index and math.isfinite(float(last[t]))
        ]
        if not available:
            return flat
        w = sign * GROSS / len(available)
        out = dict(flat)
        for t in available:
            out[t] = float(w)
        return out
