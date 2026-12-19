"""HARA decomposition: CRRA stocks on excess wealth plus a financing bond.

Paper: Shen, Y., Li, C., Scaillet, O. and Jiang, Y. (2025), "Dynamic Portfolio
Allocation Under Market Incompleteness and Wealth Effects", Operations
Research. doi:10.1287/opre.2024.0976

Rules (meta.json "rules"):
1. At each month-end, take month-end closes of SPY and IEF from the available
   history (at most about 500 sessions).
2. Simulate a synthetic wealth path W starting at 1.0 at the first month-end in
   the window, using the same rule below each month. Monthly returns of SPY and
   IEF are used with the weights chosen at the previous month-end.
3. The subsistence floor F starts at 0.6 and grows each month by the IEF
   return, because the financing bond portfolio holds exactly F in IEF.
4. Excess-wealth ratio e = max(0, (W - F) / W).
5. Target stock weight = 1.5 * e, capped at 1.5. The 1.5 is an assumed Merton
   fraction (risk premium divided by gamma times variance).
6. Target IEF weight = min(1, F / W). If W <= F, the stock weight is 0 and IEF
   is 1.0.
7. Set the weights at the latest month-end. Total gross exposure is at most
   2.5, so scale both weights proportionally so that gross is at most 2.
8. Weights may sum above 1 (leverage). The strategy is expected to hold fewer
   stocks and more bonds only after large drawdowns, so it is mostly long
   equities.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  first row (possibly a partial month at the window start) is the starting
  month-end with W = 1.0 and F = 0.6. The decision date's close is the last row
  (on the engine's forced first decision, which is not a month-end, the latest
  close stands in for it).
* The wealth path uses the weights after the gross scaling step. W is clamped
  at a small positive value so the ratios stay defined. The scaling is applied
  only when gross > 2 (with W > F the gross is 1 + 0.5e <= 1.5, so it rarely if
  ever binds).
* lookback = 500 sessions, as stated in rule 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

STOCK = "SPY"
BOND = "IEF"
W0 = 1.0
FLOOR0 = 0.6
MERTON = 1.5
MAX_STOCK = 1.5
MAX_BOND = 1.0
MAX_GROSS = 2.0
MIN_WEALTH = 1e-9


def _target(wealth: float, floor: float) -> tuple[float, float]:
    """Stock and bond weights for wealth W and floor F (rules 4-7)."""
    if wealth <= floor:
        return 0.0, 1.0
    e = max(0.0, (wealth - floor) / wealth)
    w_stock = min(MERTON * e, MAX_STOCK)
    w_bond = min(MAX_BOND, floor / wealth)
    gross = abs(w_stock) + abs(w_bond)
    if gross > MAX_GROSS:
        scale = MAX_GROSS / gross
        w_stock *= scale
        w_bond *= scale
    return w_stock, w_bond


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[[STOCK, BOND]].groupby(prices.index.to_period("M")).last()
        rets = month_end.pct_change().iloc[1:]

        wealth, floor = W0, FLOOR0
        w_stock, w_bond = _target(wealth, floor)
        for r_stock, r_bond in zip(rets[STOCK].to_numpy(), rets[BOND].to_numpy()):
            rs = float(r_stock) if pd.notna(r_stock) else 0.0
            rb = float(r_bond) if pd.notna(r_bond) else 0.0
            wealth = max(wealth * (1.0 + w_stock * rs + w_bond * rb), MIN_WEALTH)
            floor = floor * (1.0 + rb)
            w_stock, w_bond = _target(wealth, floor)

        return {STOCK: float(w_stock), BOND: float(w_bond)}
