"""Momentum conditional on the market state.

Paper: Cooper, M. J., Gutierrez, R. C. and Hameed, A. (2004), "Market States and
Momentum", The Journal of Finance 59(3), 1345-1365.
doi:10.1111/j.1540-6261.2004.00665.x

Rules (meta.json "rules"):
1. Decide at the last session of each month. A month-end close is the adjusted
   close on the last session of a calendar month; the decision date is month-end
   m, and month-end m-n is the one n months earlier.
2. Market state: compute SPY's return from month-end m-24 to month-end m. The
   state is UP if this return is zero or positive, and DOWN if it is negative.
3. If the state is DOWN, set every weight to zero (all cash) for the coming month.
4. If the state is UP, build six momentum cohorts, one for each formation month
   s = m, m-1, m-2, m-3, m-4 and m-5 (overlapping six-month holding periods).
5. For the cohort of formation month s, each stock's signal is its return from
   month-end s-7 to month-end s-1: six months of returns, leaving out the most
   recent month before formation.
6. Eligible stocks in a cohort are the S&P 500 members on the decision date that
   have a price at month-end s-7, at month-end s-1 and on the decision date. SPY
   is never ranked.
7. In each cohort, rank eligible stocks by the signal. With N eligible stocks and
   k = floor(N/10), the winners are the k highest and the losers the k lowest;
   ties are broken by ticker in alphabetical order.
8. Each cohort gives every winner a weight of +(1/6)/k and every loser a weight
   of -(1/6)/k.
9. A stock's target weight is the sum of its weights across the six cohorts, so
   opposite positions net out. Before netting, the long side totals 100% of NAV
   and the short side 100%, so gross exposure is at most 2.
10. SPY always has weight zero. The market state is re-checked every month and
    applies to all six cohorts at once. The strategy is expected to be out of the
    market only rarely, after a two-year decline.

Implementation notes
* A month-end close is the last row of each calendar month in the window (missing
  prices are not filled from earlier days). The decision date is the last row.
  The engine's forced initial decision is not a month-end; there the latest close
  stands in for month-end m.
* DEVIATION from rule 2: lookback = 502 sessions, the most the index price
  history allows. This often stops a few sessions (usually 1 to 4) short of
  month-end m-24. In that case SPY's oldest close in the window, early in month
  m-23, stands in for the month-end m-24 close. When month-end m-24 is in the
  window, it is used.
* Each cohort is ranked once, from highest to lowest signal with tied tickers in
  alphabetical order. Winners are the first k and losers the last k.
* If the window is too short for the market state, SPY lacks a price at either
  end of it, or any cohort has k = 0, the portfolio is flat.
* If rounding puts gross exposure at the limit of 2, the weights are scaled down
  by a negligible amount.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
STATE_MONTHS = 24
COHORTS = 6
FORMATION_MONTHS = 6
SKIP_MONTHS = 1
FRACTION_DIVISOR = 10
LOOKBACK = 502
GROSS_CAP = 1.999999
ZERO_TOLERANCE = 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]
        if len(month_end) < STATE_MONTHS or MARKET not in prices.columns:
            return {}

        if len(month_end) > STATE_MONTHS:
            market_then = float(month_end[MARKET].iloc[-1 - STATE_MONTHS])
        elif len(prices) >= LOOKBACK:
            # Full window starting in month m-23: oldest close stands in for m-24.
            market_then = float(prices[MARKET].iloc[0])
        else:
            return {}
        market_now = float(month_end[MARKET].iloc[-1])
        if math.isnan(market_then) or math.isnan(market_now):
            return {}
        if market_now / market_then - 1.0 < 0.0:
            return {}

        names = sorted(t for t in prices.columns if t != MARKET)
        stocks = month_end[names]
        now = stocks.iloc[-1]
        total = pd.Series(0.0, index=names)

        for age in range(COHORTS):
            # Formation month s = m - age; signal runs from s-7 to s-1.
            end = stocks.iloc[-1 - age - SKIP_MONTHS]
            start = stocks.iloc[-1 - age - SKIP_MONTHS - FORMATION_MONTHS]
            eligible = start.notna() & end.notna() & now.notna()
            signal = end[eligible] / start[eligible] - 1.0
            k = len(signal) // FRACTION_DIVISOR
            if k < 1:
                return {}

            ranked = (-signal).sort_values(kind="stable").index
            stake = 1.0 / COHORTS / k
            total.loc[ranked[:k]] += stake
            total.loc[ranked[-k:]] -= stake

        total = total[total.abs() > ZERO_TOLERANCE]
        gross = float(total.abs().sum())
        if gross > GROSS_CAP:
            total = total * (GROSS_CAP / gross)

        return {t: float(w) for t, w in total.items()}
