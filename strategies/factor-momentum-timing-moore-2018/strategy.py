"""Long-short factor momentum across style ETFs.

Paper: Moore, H. (2018), "Practical Applications of Factors Timing Factors"
(on Wai Lee's article on factor timing), Practical Applications 5(3).
doi:10.3905/pa.2018.5.3.245

Rules (meta.json "rules"):
1. The universe is five ETFs: USMV, QUAL, MTUM, VLUE and IWM.
2. Decide on the last trading session of each month.
3. For each ETF, take its month-end adjusted closing prices (the last close of
   each calendar month, with the decision date as the current month-end). The
   signal is the current month-end close divided by the month-end close 12
   months earlier, minus 1. No recent month is skipped.
4. Rank the five ETFs by this signal from highest to lowest. Break exact ties
   by the order in which the ETFs are listed above.
5. Give each of the two highest-ranked ETFs a weight of +50% of NAV.
6. Give each of the two lowest-ranked ETFs a weight of -50% of NAV.
7. Give the middle-ranked ETF a weight of 0. The portfolio is then 100% long and
   100% short (gross exposure 200%, net 0).
8. If any of the five ETFs lacks the 13 month-end closes needed for the signal,
   hold no positions.
9. Keep the positions until the next month-end, when the ranking is recomputed.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the current month-end. (The
  engine's one forced initial decision, before the out-of-sample start, is not a
  month-end; there the latest close stands in for it.)
* lookback = 300 sessions always contains at least 13 calendar months.
* "Hold no positions" is a zero weight for all five ETFs.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_MONTHS = 12
N_LONG = 2
N_SHORT = 2
POSITION = 0.50


class Strategy(BaseStrategy):
    universe = ["USMV", "QUAL", "MTUM", "VLUE", "IWM"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < SIGNAL_MONTHS + 1:
            return flat
        window = month_end[self.universe].iloc[-(SIGNAL_MONTHS + 1):]
        if window.isna().any().any():
            return flat

        signal = window.iloc[-1] / window.iloc[0] - 1.0
        # sorted() is stable, so exact ties keep the listed order of the universe.
        ranked = sorted(self.universe, key=lambda t: -float(signal[t]))

        target = dict(flat)
        for ticker in ranked[:N_LONG]:
            target[ticker] = POSITION
        for ticker in ranked[-N_SHORT:]:
            target[ticker] = -POSITION
        return target
