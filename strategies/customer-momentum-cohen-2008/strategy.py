"""Customer momentum across supplier and customer industries.

Paper: Cohen, L. H. and Frazzini, A. (2008), "Economic Links and Predictable
Returns", The Journal of Finance. doi:10.1111/j.1540-6261.2008.01379.x

Rules (meta.json "rules"):
1. The supplier-to-customer map is fixed. XME (metals and mining) has customers
   ITB, CARZ and XLI. WOOD (timber and forestry) has customer ITB. OIH (oil
   services) has customer XOP. PBJ (food and beverage) has customer XRT. IHI
   (medical devices) has customer IHF. XPH (pharmaceuticals) has customer IHF.
   IYT (transportation) has customers XRT and XLI. XLB (materials) has
   customers ITB and XLI.
2. At the last session of each month, compute each customer ETF's one-month
   return: its adjusted close on that day divided by its adjusted close at the
   previous month-end, minus 1.
3. Each supplier ETF's signal is the equal-weighted average of the one-month
   returns of its customer ETFs. The supplier's own return is not used.
4. Rank the eight supplier ETFs by signal. Go long the 2 highest at +50% of NAV
   each and short the 2 lowest at -50% of NAV each (100% long, 100% short, gross
   exposure 200%).
5. The other four supplier ETFs and all customer ETFs have weight 0. Ties in the
   ranking are broken alphabetically by ticker (the earlier ticker ranks higher).
6. Only supplier ETFs with a valid signal are ranked. If fewer than 4 have one,
   hold no positions. Positions are held until the next month-end.

Implementation notes
* The previous month-end close is the last available close in the calendar month
  before the decision date's month. The current close is the decision date's row.
  (The engine's one forced initial decision is not a month-end; there the latest
  close stands in for it.)
* A supplier's signal is valid only if all its customers have a return and the
  supplier itself has a price on the decision date.
* IHI and XPH share their only customer (IHF), so their signals always tie and
  IHI always ranks above XPH.
* lookback = 30 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

CUSTOMERS = {
    "XME": ["ITB", "CARZ", "XLI"],
    "WOOD": ["ITB"],
    "OIH": ["XOP"],
    "PBJ": ["XRT"],
    "IHI": ["IHF"],
    "XPH": ["IHF"],
    "IYT": ["XRT", "XLI"],
    "XLB": ["ITB", "XLI"],
}
N_LONG = 2
N_SHORT = 2
POSITION = 0.50
MIN_VALID = 4


class Strategy(BaseStrategy):
    universe = [
        "XME", "WOOD", "OIH", "PBJ", "IHI", "XPH", "IYT", "XLB",
        "ITB", "CARZ", "XLI", "XOP", "XRT", "IHF",
    ]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        months = prices.index.to_period("M")
        previous = prices.loc[months == months[-1] - 1]
        if previous.empty:
            return target

        close = prices.iloc[-1]
        returns = close / previous.ffill().iloc[-1] - 1.0

        signals: dict[str, float] = {}
        for supplier, customers in CUSTOMERS.items():
            values = [float(returns[c]) for c in customers]
            if pd.notna(close[supplier]) and all(math.isfinite(v) for v in values):
                signals[supplier] = sum(values) / len(values)

        if len(signals) < MIN_VALID:
            return target

        ranked = sorted(signals, key=lambda t: (-signals[t], t))
        for ticker in ranked[:N_LONG]:
            target[ticker] = POSITION
        for ticker in ranked[-N_SHORT:]:
            target[ticker] = -POSITION
        return target
