"""Monthly growth-value inertia, benchmark-hedged across seven equity markets.

Paper: Salotra, G. and Pinsky, E. (2026), "Inertia or Reversal? Cost-Aware
Optimization of Growth-Value Rotation with Exchange-Traded Funds", Risks 14, 262.
doi:10.3390/risks14110262

Rules (meta.json "rules"):
1. The portfolio has seven equal sleeves of 1/7 each, one per triplet
   (benchmark, growth, value): (IWB, IWF, IWD), (IWR, IWP, IWS),
   (IWM, IWO, IWN), (IVV, IVW, IVE), (IJH, IJK, IJJ), (IJR, IJT, IJS),
   (EFA, EFG, EFV).
2. On the last session of each month, compute for each triplet the total return
   of the value ETF and of the growth ETF over the month just completed
   (adjusted close at this month-end divided by adjusted close at the previous
   month-end, minus 1). The spread is the value return minus the growth return.
3. Inertia: if the spread is positive, the sleeve selects the value ETF; if it
   is negative, the sleeve selects the growth ETF. There is no threshold, band
   or filter.
4. If the spread is exactly zero, the sleeve keeps its previous selection, that
   is the one given by the most recent earlier month with a non-zero spread.
5. Each sleeve holds +1/7 of NAV in its selected style ETF and -1/7 of NAV in
   its benchmark ETF (the active overlay: strategy minus benchmark). Gross
   exposure is 2 and net exposure is zero.
6. Weights are set from month-end closes, traded at the next session's close,
   and reset to these targets once a month.

Implementation notes
* Month-end closes are the last available adjusted close of each calendar month.
* The engine's forced initial decision is not a month-end. There the unfinished
  month is dropped, so the "month just completed" is the previous calendar month.
* A zero spread steps back month by month (within the window) to the last
  non-zero spread. If there is none, or the sleeve lacks two month-end prices,
  both of its legs are left at zero.
* 1/7 is written as 0.142857 so that rounding cannot push gross exposure above 2.
* lookback = 260 sessions (about 12 months of month-ends).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# (benchmark, growth, value)
TRIPLETS = [
    ("IWB", "IWF", "IWD"),
    ("IWR", "IWP", "IWS"),
    ("IWM", "IWO", "IWN"),
    ("IVV", "IVW", "IVE"),
    ("IJH", "IJK", "IJJ"),
    ("IJR", "IJT", "IJS"),
    ("EFA", "EFG", "EFV"),
]
SLEEVE = 0.142857


class Strategy(BaseStrategy):
    universe = [ticker for triplet in TRIPLETS for ticker in triplet]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]
        returns = month_end / month_end.shift(1) - 1.0

        target = {ticker: 0.0 for ticker in self.universe}
        if len(returns) < 2:
            return target

        for benchmark, growth, value in TRIPLETS:
            spread = returns[value] - returns[growth]
            if pd.isna(spread.iloc[-1]) or pd.isna(month_end[benchmark].iloc[-1]):
                continue
            non_zero = spread[spread.notna() & (spread != 0.0)]
            if non_zero.empty:
                continue
            selected = value if non_zero.iloc[-1] > 0.0 else growth
            target[selected] = SLEEVE
            target[benchmark] = -SLEEVE
        return target
