"""Mean reversion across national stock markets.

Paper: Balvers, R. J., Wu, Y. and Gilliland, E. (2000), "Mean Reversion across
National Stock Markets and Parametric Contrarian Investment Strategies", The
Journal of Finance. doi:10.1111/0022-1082.00225

Rules (meta.json "rules"):
1. Universe: SPY, EWA, EWO, EWK, EWC, EDEN, EWQ, EWG, EWH, EWI, EWJ, EWN, ENOR,
   EWS, EWP, EWD, EWL, EWU. Decide on the last session of each month.
2. Take month-end adjusted closes: the last close of each calendar month in the
   history window, including the decision date. Use the most recent 33 month-end
   closes, or all of them if fewer are available. If fewer than 24 are
   available, hold nothing.
3. For each ETF i and each of those month-ends, compute the relative log price
   z_i = ln(price of i) - ln(price of SPY). For SPY itself z is always zero.
4. Compute each ETF's deviation d_i = z_i on the decision date minus the average
   of z_i over the month-ends used (the current one included).
5. The expected relative return is taken to be proportional to -d_i, with the
   same reversion speed for every country and no separate trend in the relative
   price. SPY's score is therefore zero.
6. Rank all eligible ETFs by d_i. An ETF is eligible only if it has a price at
   every month-end used.
7. Go long the 3 ETFs with the lowest d_i (highest expected return) at +1/3 of
   NAV each, and short the 3 with the highest d_i at -1/3 of NAV each. All other
   ETFs have zero weight. Gross exposure is 200% and net exposure is zero.
8. Rebalance to these weights every month. If fewer than 6 ETFs are eligible,
   hold nothing.

Implementation notes
* A month-end close is the price on the last session (row) of each calendar month
  in the window. A missing price on that row is not filled from an earlier day,
  so the ETF is ineligible.
* The decision date is the last row and counts as the current month-end. (This
  also applies to the engine's one forced initial decision, which is not a
  month-end.)
* Every z_i needs SPY's price, so nothing is held if SPY lacks a price at any
  month-end used.
* Ties in d_i are broken by ticker name.
* lookback = 700 sessions (about 33 months) covers the 33 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

REFERENCE = "SPY"
MAX_MONTHS = 33
MIN_MONTHS = 24
N_SIDE = 3
SIDE_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWA", "EWO", "EWK", "EWC", "EDEN", "EWQ", "EWG", "EWH",
        "EWI", "EWJ", "EWN", "ENOR", "EWS", "EWP", "EWD", "EWL", "EWU",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).tail(1).iloc[-MAX_MONTHS:]
        if len(month_end) < MIN_MONTHS or month_end[REFERENCE].isna().any():
            return target

        eligible = [t for t in self.universe if month_end[t].notna().all()]
        if len(eligible) < 2 * N_SIDE:
            return target

        log_prices = np.log(month_end[eligible])
        z = log_prices.sub(np.log(month_end[REFERENCE]), axis=0)
        deviation = z.iloc[-1] - z.mean()

        ranked = sorted(eligible, key=lambda t: (float(deviation[t]), t))
        for t in ranked[:N_SIDE]:
            target[t] = SIDE_WEIGHT
        for t in ranked[-N_SIDE:]:
            target[t] = -SIDE_WEIGHT
        return target
