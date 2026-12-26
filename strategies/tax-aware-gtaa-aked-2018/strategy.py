"""Global tactical asset allocation overlay (value and momentum).

Paper: Aked, M., Arnott, R. D., Bouchey, P., Li, T. and Shakernia, O. (2018),
"Tactical and Tax Aware GTAA", The Journal of Portfolio Management 45(2).
doi:10.3905/jpm.2018.45.2.023

Rules (meta.json "rules"):
1. Universe: SPY, IWM, EFA, EEM, IEF, TLT, LQD, HYG, VNQ, DBC and GLD. Decide
   at the last session of each month using month-end adjusted closes, where
   P(t) is the current month-end close and P(t-k) is the close k month-ends
   earlier.
2. Momentum score of each ETF: P(t) / P(t-12) - 1.
3. Value score of each ETF (a price-based stand-in for cheapness):
   minus (P(t-12) / P(t-30) - 1), so assets that fell or lagged in the 18
   months before the momentum window score higher.
4. Rank the ETFs on each score separately, in ascending order (1 = lowest
   score, N = highest, ties get the average rank), and add the two ranks to get
   a combined score.
5. Subtract the cross-sectional mean of the combined score from each ETF's
   score. Set each weight proportional to this demeaned score, scaled so that
   the positive weights sum to +50% and the negative weights sum to -50% of NAV
   (gross exposure 100%, net zero).
6. Only ETFs with all 31 month-end closes are ranked. If fewer than 6 qualify,
   or all combined scores are equal, hold nothing.
7. Hold the weights until the next month-end. Capital not used by the positions
   stays in cash.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. The decision date's close is the current month-end close. (At the
  engine's forced initial decision, which is not a month-end, the latest close
  stands in for it.)
* lookback = 660 sessions covers the 31 month-ends from t-30 to t.
* ETFs that are not ranked get weight 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
VALUE_MONTHS = 30
MONTH_ENDS_NEEDED = VALUE_MONTHS + 1
MIN_RANKED = 6
SIDE_EXPOSURE = 0.50


class Strategy(BaseStrategy):
    universe = [
        "SPY", "IWM", "EFA", "EEM", "IEF", "TLT",
        "LQD", "HYG", "VNQ", "DBC", "GLD",
    ]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTH_ENDS_NEEDED:
            return flat
        window = month_end.iloc[-MONTH_ENDS_NEEDED:]
        ranked = [t for t in self.universe if window[t].notna().all()]
        if len(ranked) < MIN_RANKED:
            return flat

        closes = window[ranked]
        now = closes.iloc[-1]
        momentum_start = closes.iloc[-(MOMENTUM_MONTHS + 1)]
        value_start = closes.iloc[-(VALUE_MONTHS + 1)]

        momentum = now / momentum_start - 1.0
        value = -(momentum_start / value_start - 1.0)
        combined = momentum.rank(method="average") + value.rank(method="average")
        if combined.max() == combined.min():
            return flat

        demeaned = combined - combined.mean()
        positive_sum = float(demeaned[demeaned > 0.0].sum())
        scaled = demeaned / positive_sum * SIDE_EXPOSURE

        return {**flat, **{t: float(scaled[t]) for t in ranked}}
