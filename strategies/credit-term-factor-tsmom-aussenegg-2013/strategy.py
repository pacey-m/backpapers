"""Credit and term-slope factor spreads with 12-month time-series momentum.

Paper: Aussenegg, W., Götz, L. and Jelic, R. (2013), "Common Factors in the
Performance of European Corporate Bonds - Evidence before and after the
Financial Crisis", European Financial Management. doi:10.1111/eufm.12009

Rules (meta.json "rules"):
1. Use month-end adjusted closes of LQD, IEF and TLT.
2. Define the default factor return as the LQD monthly return minus the IEF
   monthly return. Define the slope factor return as the TLT monthly return
   minus the IEF monthly return.
3. At each month-end, compute each factor's cumulative return over the last
   12 months, compounding the monthly spread returns. Set s_default = +1 if
   its cumulative value is positive, otherwise -1. Do the same for s_slope.
4. Target weights: LQD = +0.5*s_default; TLT = +0.5*s_slope;
   IEF = -0.5*s_default - 0.5*s_slope. The remainder is cash, which earns
   nothing.
5. Gross exposure is at most 1.5 (LQD 0.5, TLT 0.5, IEF up to 1.0, so below
   the cap of 2). The portfolio is long or short each spread at all times,
   with no flat state.
6. Rebalance monthly and hold until the next month-end. No signal is computed
   until 12 months of history exist.

Implementation notes
* Month-end closes are the last close of each calendar month in the window;
  the decision date's close is the latest row. (At the engine's one forced
  initial decision, which is not a month-end, the latest close stands in for
  the current month-end.)
* 12 monthly spread returns need 13 month-end closes. The cumulative value is
  compounded, prod(1 + spread) - 1, as rule 3 says (the extraction notes
  suggested a plain sum; the rules take precedence).
* A cumulative value of exactly zero gives -1 ("otherwise -1").
* lookback = 300 sessions (about 14 months) always holds 13 month-ends; if
  fewer are available the strategy holds cash (rule 6).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_MONTHS = 12
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["LQD", "IEF", "TLT"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MOM_MONTHS + 1:
            return {}
        rets = month_end.iloc[-(MOM_MONTHS + 1):].pct_change().iloc[1:]
        default_spread = rets["LQD"] - rets["IEF"]
        slope_spread = rets["TLT"] - rets["IEF"]
        cum_default = float((1.0 + default_spread).prod()) - 1.0
        cum_slope = float((1.0 + slope_spread).prod()) - 1.0
        s_default = 1.0 if cum_default > 0.0 else -1.0
        s_slope = 1.0 if cum_slope > 0.0 else -1.0
        return {
            "LQD": LEG * s_default,
            "TLT": LEG * s_slope,
            "IEF": -LEG * s_default - LEG * s_slope,
        }
