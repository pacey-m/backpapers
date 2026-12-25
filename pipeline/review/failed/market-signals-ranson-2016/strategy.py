"""Asset class timing from credit spreads and the gold price.

Paper: Ranson, R. D. (2016), "Some Empirical Foundations for Tactical Asset
Allocation", The Journal of Wealth Management 19(3).
doi:10.3905/jwm.2016.19.3.062

Rules (meta.json "rules"):
1. Decide on the last session of each month. Take month-end adjusted closes, and
   define the 12-month growth of an asset as its latest month-end close divided
   by its month-end close 12 months earlier.
2. Credit signal: divide the 12-month growth of HYG by the 12-month growth of
   IEI. If the ratio is greater than 1, spreads are treated as narrowing;
   otherwise as widening.
3. Gold signal: if the 12-month growth of GLD is greater than 1, gold is rising;
   otherwise it is falling.
4. Credit sleeve: if spreads are narrowing, hold +50% SPY and -50% IEF. If
   widening, hold -50% SPY and +50% IEF.
5. Gold sleeve: if gold is rising, hold +50% DBC and -50% IEF. If falling, hold
   -50% DBC and +50% IEF.
6. Target weights are the sum of the two sleeves for each ETF, so IEF can net to
   -100%, 0% or +100%. HYG, IEI and GLD always have zero weight.
7. No volatility scaling or further leverage. Weights are reset to these targets
   at every month-end, and any uninvested capital stays in cash.

Implementation notes
* Month-end closes are the last close of each calendar month in the window,
  including the decision date. (At the engine's forced initial decision, which
  is not a month-end, the latest close stands in for the current month-end.)
* 13 month-end closes are needed for every signal ticker (HYG, IEI, GLD); until
  then all weights are zero.
* A ratio or growth of exactly 1 counts as widening or falling.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

GROWTH_MONTHS = 12
LEG = 0.50
SIGNAL_TICKERS = ["HYG", "IEI", "GLD"]


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "DBC", "HYG", "IEI", "GLD"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices[SIGNAL_TICKERS].groupby(prices.index.to_period("M")).last()
        if len(month_end) < GROWTH_MONTHS + 1:
            return target
        latest = month_end.iloc[-1]
        earlier = month_end.iloc[-(GROWTH_MONTHS + 1)]
        if month_end.iloc[-(GROWTH_MONTHS + 1):].isna().any().any():
            return target

        growth = latest / earlier
        narrowing = bool(growth["HYG"] / growth["IEI"] > 1.0)
        gold_rising = bool(growth["GLD"] > 1.0)

        credit_side = LEG if narrowing else -LEG
        gold_side = LEG if gold_rising else -LEG

        target["SPY"] = credit_side
        target["DBC"] = gold_side
        target["IEF"] = -credit_side - gold_side
        return target
