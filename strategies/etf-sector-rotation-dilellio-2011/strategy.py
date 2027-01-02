"""Top-two sector ETF rotation on six-month returns.

Paper: DiLellio, J. A. and Stanley, D. J. (2011), "ETF trading strategies to
enhance client wealth maximization", Financial Services Review 20, 145-163.
doi:10.61190/fsr.v20i2.4698

Rules (meta.json "rules"):
1. The candidates are ten ETFs ranked together: the sector SPDRs XLY, XLP, XLE,
   XLF, XLV, XLI, XLB, XLK and XLU, plus the Russell 2000 ETF IWM.
2. At the last session of each month, compute each ETF's six-month return: its
   adjusted close at this month-end divided by its adjusted close at the
   month-end six months earlier, minus 1. No recent month is skipped.
3. Each month, select the two ETFs with the highest six-month returns and hold
   them long at 50% of NAV each (equal weighting is our choice). There is no
   cash filter or stop, so the portfolio is always fully invested.
4. Trade only when the selected pair changes: if the same two ETFs are selected
   as last month, leave the positions as they are; otherwise sell what dropped
   out and set both selected ETFs to 50% (not re-balancing an unchanged pair is
   our choice).

Implementation notes
* Month-end closes are the last close of each calendar month in the window, so
  the decision date's close is the "current month-end close". At the engine's
  forced initial decision, which is not a month-end, the latest close stands in
  for it.
* Seven month-end observations are needed (the current one and six earlier).
  lookback = 170 sessions always contains them.
* Last month's pair is read from ctx.holdings: if the held tickers equal the
  selected pair (order does not matter), return None (no trade).
* Exact ties in return are broken by the order of the instruments list.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = 6
TOP_N = 2
SLICE = 0.50


class Strategy(BaseStrategy):
    universe = ["XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLK", "XLU", "IWM"]
    rebalance = "M"
    lookback = 170

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        if len(month_end) <= RETURN_MONTHS:
            return None
        returns = month_end.iloc[-1] / month_end.iloc[-1 - RETURN_MONTHS] - 1.0
        # A stable sort keeps the instruments-list order among exact ties.
        ranked = returns.dropna().sort_values(ascending=False, kind="stable")
        if len(ranked) < TOP_N:
            return None
        selected = list(ranked.index[:TOP_N])
        if set(ctx.holdings) == set(selected):
            return None
        return {ticker: SLICE for ticker in selected}
