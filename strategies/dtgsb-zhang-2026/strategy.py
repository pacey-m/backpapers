"""Drawdown-scaled trend-gated four-asset budget.

Paper: Zhang, X., Li, H. and Liao, J. (2026), "Systematic risk control under
realistic frictions in multi-asset allocation", Journal of Derivatives and
Quantitative Studies. doi:10.1108/jdqs-07-2026-0055

Rules (meta.json "rules"):
1. Decide at the last session of each month. A month-end close is the last
   adjusted close of a calendar month, with the current decision date counting
   as the latest one.
2. Trend gate: for each of SPY, IEF, GLD and DBC, the gate is on if the
   month-end close is strictly above the simple average of the last 10
   month-end closes (including the current one), and off otherwise.
3. Trend-gated budget: each ETF has a strategic budget of 25%. Its gated weight
   is 25% if its gate is on and 0% if it is off. Budgets of gated-off ETFs are
   not redistributed.
4. Reference portfolio, used only to measure drawdown: take the last 13
   month-ends m0..m12, where m12 is the decision date. Start with value V = 1 at
   m0. For each k from 0 to 11, compute the gated weights w as of month-end mk
   (using only closes up to mk). For every session d after mk up to and
   including m(k+1), V(d) = V(mk) * (1 + sum over ETFs of
   w_i * (P_i(d) / P_i(mk) - 1)). The reference portfolio has no costs and no
   drawdown scaling.
5. Drawdown: DD = 1 - V(m12) / (maximum of V over all daily values from m0 to
   m12, including the starting value 1).
6. Exposure multiplier s: s = 1 if DD <= 5%; s = 0.5 if DD >= 10%; in between,
   s = 1 - 0.5 * (DD - 5%) / 5%.
7. Target weight of each ETF = s * its current gated weight. All remaining
   capital is held in cash earning nothing. There are no short positions and no
   leverage.
8. If fewer than 22 month-end closes are available for all four ETFs, hold only
   cash.
9. Each ETF is expected to be gated off for a substantial part of the time
   (roughly a quarter to a half of months, varying by asset), so the portfolio
   is often only partly invested. (A description; nothing to implement.)

Implementation notes
* Missing daily prices are forward-filled before computing.
* Month-end closes are the last row of each calendar month in the window, kept
  with their actual dates. The decision date is the last row, so it is m12.
  (The engine's one forced initial decision is not a month-end; there the latest
  close stands in for it.)
* lookback = 500 sessions (about 24 months) covers the 22 month-ends needed:
  10 for the gate at m0 plus 12 further months.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
BUDGET = 0.25
REFERENCE_MONTHS = 12
MIN_MONTH_ENDS = 22
DD_START = 0.05
DD_FULL = 0.10
MAX_CUT = 0.5


def gated_weights(month_end: pd.DataFrame, i: int) -> pd.Series:
    """Trend-gated weights as of month-end row ``i``, using closes up to it."""
    window = month_end.iloc[i - SMA_MONTHS + 1 : i + 1]
    return (window.iloc[-1] > window.mean()).astype(float) * BUDGET


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "GLD", "DBC"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        daily = prices[self.universe].ffill().dropna()
        last_of_month = ~daily.index.to_period("M").duplicated(keep="last")
        month_end = daily.loc[last_of_month]
        if len(month_end) < MIN_MONTH_ENDS:
            return {t: 0.0 for t in self.universe}

        last = len(month_end) - 1
        value = 1.0
        peak = 1.0
        for i in range(last - REFERENCE_MONTHS, last):
            held = gated_weights(month_end, i)
            start = month_end.index[i]
            end = month_end.index[i + 1]
            segment = daily.loc[(daily.index > start) & (daily.index <= end)]
            returns = segment / month_end.iloc[i] - 1.0
            path = value * (1.0 + (returns * held).sum(axis=1))
            peak = max(peak, float(path.max()))
            value = float(path.iloc[-1])

        drawdown = 1.0 - value / peak
        severity = min(max((drawdown - DD_START) / (DD_FULL - DD_START), 0.0), 1.0)
        scale = 1.0 - MAX_CUT * severity

        current = gated_weights(month_end, last)
        return {t: float(scale * current[t]) for t in self.universe}
