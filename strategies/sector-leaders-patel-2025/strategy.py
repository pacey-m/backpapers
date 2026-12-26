"""Sector leaders proxy: cap-weighted minus equal-weighted sectors.

Paper: Patel, S. (2025), "Leader vs. Likely Leader Portfolios: Tactical Sector
Allocation", The Journal of Wealth Management. doi:10.3905/jwm.2025.1.287

Rules (meta.json "rules"):
1. Use ten sector pairs (cap-weighted ETF, equal-weighted ETF): energy XLE/RSPG,
   materials XLB/RSPM, industrials XLI/RSPN, consumer discretionary XLY/RSPD,
   consumer staples XLP/RSPS, health care XLV/RSPH, financials XLF/RSPF,
   information technology XLK/RSPT, utilities XLU/RSPU, real estate XLRE/RSPR.
2. Rebalance on the last trading session of each month.
3. A pair is available if both of its ETFs have a closing price on the decision
   date. Let N be the number of available pairs (normally 10).
4. For each available pair, set the weight of the cap-weighted ETF to +1/N and
   the weight of the equal-weighted ETF to -1/N (normally +10% and -10%), giving
   100% long and 100% short of NAV.
5. Unavailable pairs get zero weight on both ETFs. There is no timing signal:
   the spread is always held and reset to equal weights each month.

Implementation notes
* Gross exposure is exactly the engine's limit of 2, so every weight is shrunk by
  one part in a billion to keep floating-point rounding from exceeding it.
* Full target weights are returned at every decision, including the engine's
  forced initial decision (which is not a month-end).
* Only the decision date's closes are used, so a short lookback is enough.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    ("XLE", "RSPG"),
    ("XLB", "RSPM"),
    ("XLI", "RSPN"),
    ("XLY", "RSPD"),
    ("XLP", "RSPS"),
    ("XLV", "RSPH"),
    ("XLF", "RSPF"),
    ("XLK", "RSPT"),
    ("XLU", "RSPU"),
    ("XLRE", "RSPR"),
]
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = [
        "XLE", "XLB", "XLI", "XLY", "XLP", "XLV", "XLF", "XLK", "XLU", "XLRE",
        "RSPG", "RSPM", "RSPN", "RSPD", "RSPS", "RSPH", "RSPF", "RSPT", "RSPU", "RSPR",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        available = [
            (cap, equal)
            for cap, equal in PAIRS
            if pd.notna(close[cap]) and pd.notna(close[equal])
        ]
        target = {ticker: 0.0 for ticker in self.universe}
        if not available:
            return target

        size = ROUNDING_GUARD / len(available)
        for cap, equal in available:
            target[cap] = size
            target[equal] = -size
        return target
