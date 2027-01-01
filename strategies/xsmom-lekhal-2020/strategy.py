"""Six-month winner-minus-loser stock momentum, tested on S&P 500 members.

Paper: Lekhal, M. and El Oubani, A. (2020), "Does the Adaptive Market Hypothesis
explain the evolution of emerging markets efficiency? Evidence from the Moroccan
financial market", Heliyon 6(7), e04429. doi:10.1016/j.heliyon.2020.e04429

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, use the S&P 500 members on that
   date (our choice, replacing all Casablanca-listed stocks). A stock is eligible
   for a ranking if it has a close on the decision date and at both month-ends
   that bound that ranking's formation window.
2. At the end of month t, compute each eligible stock's formation return over the
   six months t-6 to t-1, skipping month t: the close on the last session of
   month t-1 divided by the close on the last session of month t-7, minus 1.
3. Sort eligible stocks by formation return into quintiles. With N eligible
   stocks, the winners are the floor(N/5) highest returns and the losers the
   floor(N/5) lowest (rounding is our choice). Buy the winners and sell short the
   losers, with no market, liquidity, volatility or crisis filter.
4. Within one monthly cohort, winners are equally weighted and together total
   +100%, and losers are equally weighted and together total -100%.
5. Holding period is six months with monthly rebalancing and overlapping
   portfolios: at each month-end t, average with weight 1/6 each the six cohorts
   formed at month-ends t, t-1, t-2, t-3, t-4 and t-5, each ranked on its own
   six-month window with the same one-month skip. A stock's target weight is the
   sum of its weights across the six cohorts, so long and short positions in the
   same stock net out. Gross exposure is at most 200% and net exposure is zero.
   Cohort weights are reset to equal weights at each rebalance (our choice).

Implementation notes
* A month-end close is the close on the last session of a calendar month, taken
  as that exact row: a missing value there is not filled from earlier sessions,
  so the stock is not eligible for that ranking.
* With M[-1] the row of month t, the cohort formed at month-end t-k (k = 0..5)
  has formation return M[-2-k] / M[-8-k] - 1. All six need 13 month-ends.
* Every cohort is re-ranked among the members on the current decision date.
* The engine's forced initial decision is not a month-end; the decision date
  stands in for the end of month t there.
* If fewer than six cohorts can be formed (short history, or fewer than five
  eligible stocks in a ranking), the portfolio is flat.
* Ties in formation return are broken by ticker (stable sort of returns ordered
  by ticker).
* lookback = 280 sessions always reaches back to the month-end of t-12.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 6
SKIP_MONTHS = 1
HOLDING_MONTHS = 6
QUANTILES = 5
MONTH_ENDS_NEEDED = SKIP_MONTHS + FORMATION_MONTHS + HOLDING_MONTHS
ZERO_TOLERANCE = 1e-12  # floating-point residue left when positions net out


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last_of_month = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[last_of_month]
        if len(month_end) < MONTH_ENDS_NEEDED:
            return {}

        close = prices.iloc[-1]
        tradable = sorted(prices.columns[close.notna().to_numpy()])
        total = pd.Series(0.0, index=tradable)

        for k in range(HOLDING_MONTHS):
            end = month_end.iloc[-1 - SKIP_MONTHS - k][tradable]
            start = month_end.iloc[-1 - SKIP_MONTHS - FORMATION_MONTHS - k][tradable]
            formation = (end / start - 1.0).dropna()
            count = len(formation) // QUANTILES
            if count == 0:
                return {}
            ranked = formation.sort_values(kind="stable")
            slice_weight = 1.0 / (HOLDING_MONTHS * count)
            total.loc[ranked.index[-count:]] += slice_weight
            total.loc[ranked.index[:count]] -= slice_weight

        return {str(t): float(w) for t, w in total.items() if abs(w) > ZERO_TOLERANCE}
