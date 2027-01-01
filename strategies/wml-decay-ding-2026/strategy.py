"""US stock momentum: winners minus losers (WML) on S&P 500 members.

Paper: 丁铭扬 (2026), "Post-Publication Decay of Classic Asset-Pricing Factors:
An Updated International Replication through 2026", Zenodo.
doi:10.5281/zenodo.24852975

Rules (meta.json "rules"):
1. The universe is the members of the S&P 500 on each decision date (the paper's
   US factor covers the broad US stock market).
2. At the last session of each month t, compute each stock's momentum as its
   adjusted month-end close of month t-1 divided by that of month t-12, minus 1.
   This covers the 11 monthly returns from t-11 to t-1 and skips the latest month
   (our choice of the standard Kenneth French prior 2-12 definition).
3. Rank all members that have both month-end prices and a price on the decision
   date by this momentum. With N such stocks, let n be 0.3 times N rounded to
   the nearest whole number. The n highest are winners and the n lowest are
   losers (our choice of the French 30% breakpoints).
4. Take a long-short winners-minus-losers position: give each winner a weight of
   +1/n and each loser a weight of -1/n, so each side is 100% of NAV (equal
   weighting within each side is our choice). All other stocks get weight 0.
5. Rebalance once a month on the last session of the month and hold until the
   next one, with no volatility scaling, trend filter or stop.

Implementation notes
* A month-end close is the last available close in that calendar month, up to the
  decision date. Nothing is filled across months.
* The current month's close is not part of the signal; it is only used to check
  that the stock has a price on the decision date.
* The engine's forced first decision is not a month-end. It uses the same formula,
  with the decision date's month as month t.
* n is rounded half up, in integer arithmetic. If n < 1, nothing is held.
* Equal momentum values are ordered by ticker.
* Each weight is shrunk by a negligible factor so that floating-point summation
  cannot push gross exposure above 2.
* lookback = 300 sessions always contains the 13 month-ends needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12  # signal starts at the month-end of t-12
SKIP_MONTHS = 1        # and ends at the month-end of t-1
TAIL_TENTHS = 3        # 30% of stocks on each side
ROUNDING_GUARD = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        recent = month_end.iloc[-(SKIP_MONTHS + 1)]
        base = month_end.iloc[-(FORMATION_MONTHS + 1)]
        momentum = recent / base - 1.0
        eligible = momentum[np.isfinite(momentum) & prices.iloc[-1].notna()]

        n = (TAIL_TENTHS * len(eligible) + 5) // 10
        if n < 1:
            return {}

        ranked = eligible.sort_index().sort_values(ascending=False, kind="stable")
        weight = ROUNDING_GUARD / n
        target = {ticker: weight for ticker in ranked.index[:n]}
        target.update({ticker: -weight for ticker in ranked.index[-n:]})
        return target
