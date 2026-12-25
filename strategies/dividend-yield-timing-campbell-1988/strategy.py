"""Market timing with the dividend-price ratio.

Paper: Campbell, J. and Shiller, R. J. (1988), "The Dividend-Price Ratio and
Expectations of Future Dividends and Discount Factors", Review of Financial
Studies 1(3), 195-228. doi:10.3386/w2100

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each month.
2. Take the month-end adjusted closes of SPY (A, which includes reinvested
   dividends) and the month-end closes of ^GSPC (P, price only). Use only
   month-ends up to and including the decision date.
3. For each month-end m, compute the trailing 12-month dividend yield
   DY(m) = (A(m) / A(m-12)) / (P(m) / P(m-12)) - 1, where m-12 is the month-end
   twelve months earlier.
4. Compute the benchmark level as the simple average of the 20 most recent
   monthly DY values, including the current one. If fewer than 20 are available,
   use all of them provided there are at least 12. With fewer than 12, stay in
   cash.
5. If the current DY is strictly above that average, set the SPY weight to 100%.
   Otherwise set it to 0% and hold cash. There is no short position and no
   leverage.
6. ^GSPC is never traded (weight always 0).
7. The rule is expected to be out of the market a substantial part of the time,
   roughly half of all months. (A description; nothing to implement.)

Implementation notes
* A month-end is the last session of a calendar month on which both SPY and
  ^GSPC have a close. A month without such a session is missing, and m-12 is
  matched by calendar month, not by row position.
* The decision date's close stands for the current month. The engine's one forced
  initial decision is not a month-end; there the latest close is used.
* If the current month's DY cannot be computed, the strategy stays in cash.
* lookback = 700 sessions holds about 33 month-ends, enough for 20 DY values.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
SIGNAL = "^GSPC"
YIELD_MONTHS = 12
AVERAGE_MONTHS = 20
MIN_AVERAGE_MONTHS = 12


class Strategy(BaseStrategy):
    universe = ["SPY", "^GSPC"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {TRADED: 0.0, SIGNAL: 0.0}

        both = prices[[TRADED, SIGNAL]].dropna()
        if both.empty:
            return cash

        month_end = both.groupby(both.index.to_period("M")).last()
        months = pd.period_range(month_end.index[0], ctx.date.to_period("M"), freq="M")
        month_end = month_end.reindex(months)

        growth = month_end / month_end.shift(YIELD_MONTHS)
        dy = growth[TRADED] / growth[SIGNAL] - 1.0
        if pd.isna(dy.iloc[-1]):
            return cash

        recent = dy.dropna().iloc[-AVERAGE_MONTHS:]
        if len(recent) < MIN_AVERAGE_MONTHS:
            return cash

        invested = float(dy.iloc[-1]) > float(recent.mean())
        return {TRADED: 1.0 if invested else 0.0, SIGNAL: 0.0}
