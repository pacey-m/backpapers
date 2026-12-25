"""Commodities only after inflation surprises.

Paper: Brown, R. (2025), "Optimal Use of Commodities across Different
Portfolios", The Journal of Beta Investment Strategies.
doi:10.3905/jbis.2025.1.090

Rules (meta.json "rules"):
1. Decide at the last session of each month, using adjusted closes. TIP and IEF
   are signal-only and always have weight 0.
2. Take the month-end close (last session of each calendar month) of TIP and IEF,
   including the current month-end. For each month m compute
   d(m) = (TIP month-end close / previous TIP month-end close - 1)
   - (IEF month-end close / previous IEF month-end close - 1).
3. Recent inflation pressure R = the sum of d over the latest 3 months,
   including the current one.
4. Normal level B = 3 times the arithmetic mean of d over the 24 months
   immediately before those 3 months (these windows do not overlap).
5. Inflation surprise S = R - B. This needs 28 month-end closes (27 monthly
   differences); with fewer, hold cash.
6. If S is greater than 0.005 (0.5 percentage points), set the DBC weight to 1.0
   (100% of NAV).
7. Otherwise set the DBC weight to 0 and keep everything in cash. No shorting and
   no leverage.
8. The rule is expected to be out of the market most of the time, roughly two
   thirds or more (a prior estimate, not measured).

Implementation notes
* Month-end closes are the last row of each calendar month in the window. Only the
  latest 28 are used; if there are fewer, or any TIP or IEF value among them is
  missing, the portfolio is all cash.
* The decision date's close is the current month-end close. (The engine's one
  forced initial decision, before OOS_START, is not a month-end; there the latest
  close stands in for it.)
* Rule 8 is an expectation about the outcome, not a trading condition, so it is
  not enforced.
* The comparison in rule 6 is strict (S > 0.005).
* lookback = 600 sessions (about 28.5 months) holds at least 28 month-end closes.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_TICKERS = ["TIP", "IEF"]
RECENT_MONTHS = 3
BASELINE_MONTHS = 24
MONTH_ENDS = RECENT_MONTHS + BASELINE_MONTHS + 1
THRESHOLD = 0.005


class Strategy(BaseStrategy):
    universe = ["DBC", "TIP", "IEF"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {"DBC": 0.0, "TIP": 0.0, "IEF": 0.0}
        signal = prices[SIGNAL_TICKERS]
        month_end = signal.groupby(signal.index.to_period("M")).last()
        window = month_end.iloc[-MONTH_ENDS:]
        if len(window) < MONTH_ENDS or bool(window.isna().any().any()):
            return cash

        returns = (window / window.shift(1) - 1.0).iloc[1:]
        diff = returns["TIP"] - returns["IEF"]
        recent = float(diff.iloc[-RECENT_MONTHS:].sum())
        normal = RECENT_MONTHS * float(diff.iloc[:-RECENT_MONTHS].mean())
        surprise = recent - normal

        if surprise > THRESHOLD:
            return {"DBC": 1.0, "TIP": 0.0, "IEF": 0.0}
        return cash
