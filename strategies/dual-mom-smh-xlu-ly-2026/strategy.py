"""Dual momentum between semiconductors and utilities with a gold/cash fallback.

Paper: Ly, Q. T. (2026), "Dual Momentum in Equity-utility Portfolios: Empirical
Performance, Risk-adjusted Returns, and Volatility Dynamics", SSRN.
doi:10.2139/ssrn.7697362

Rules (meta.json "rules"):
1. On the last session of each month, take month-end adjusted closes for SMH,
   XLU, BIL and GLD.
2. For each ETF, compute the 12-month total return: the current month-end close
   divided by the close on the last session of the month 12 months earlier,
   minus 1.
3. Relative momentum: the candidate is SMH if its 12-month return is greater
   than or equal to XLU's; otherwise the candidate is XLU.
4. Absolute momentum: if the candidate's 12-month return is greater than BIL's
   12-month return, put 100% of NAV in the candidate.
5. Otherwise, if GLD's 12-month return is greater than BIL's, put 100% of NAV
   in GLD; if not, put 100% of NAV in BIL.
6. Exactly one ETF is held at weight 1.0 and all others at 0. Positions are
   held until the next month-end decision, and a trade occurs only when the
   selected ETF changes.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest row, so it is the "current month-end
  close". The engine's forced first decision is not a month-end; there the
  latest close stands in for it, and the base is still the last session of the
  calendar month 12 months before.
* If the month 12 months earlier is not in the window (fewer than 13
  month-ends), the strategy holds nothing (all weights 0).
* Rule 6: if the selected ETF is already the only holding, return None so
  nothing is traded (a single 100% position does not drift away from 100%).
* lookback = 300 sessions (about 14 months) always covers 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS = 12
RISKY_A = "SMH"
RISKY_B = "XLU"
CASH = "BIL"
SAFE = "GLD"


class Strategy(BaseStrategy):
    universe = ["SMH", "XLU", "BIL", "GLD"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        periods = prices.index.to_period("M")
        month_end = prices.groupby(periods).last()
        base_period = periods[-1] - MONTHS
        if base_period not in month_end.index:
            return {t: 0.0 for t in self.universe}

        ret = prices.iloc[-1] / month_end.loc[base_period] - 1.0

        candidate = RISKY_A if ret[RISKY_A] >= ret[RISKY_B] else RISKY_B
        if ret[candidate] > ret[CASH]:
            pick = candidate
        elif ret[SAFE] > ret[CASH]:
            pick = SAFE
        else:
            pick = CASH

        held = [t for t, w in ctx.holdings.items() if w != 0.0]
        if held == [pick]:
            return None
        return {t: (1.0 if t == pick else 0.0) for t in self.universe}
