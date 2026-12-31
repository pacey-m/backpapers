"""India month-of-year seasonality (long in September, November and December).

Paper: Bansal, V. P. (2017), "The Effect of Seasonality over Stock Exchanges in
India", Journal of Business Management and Information Systems 4(1).
doi:10.48001/jbmis.2017.0401008

Rules (meta.json "rules"):
1. Trade one instrument, INDA, as the proxy for the BSE 100 index.
2. The favourable months are September, November and December, fixed for the
   whole backtest. These are the months the paper's final regression (month
   dummies with ARIMA terms) reports as statistically significant. Nothing is
   re-estimated.
3. On the last session of each month, if the next calendar month is September,
   November or December (that is, the decision date is in August, October or
   November), set the INDA weight to 1.0 (our choice: long only, fully
   invested). Otherwise set it to 0 and hold cash. No short position is taken in
   any month.
4. Decisions are monthly and trade at the next session's close (our choice). The
   strategy is expected to be out of the market about three quarters of the time
   (9 months in 12).

Implementation notes
* Only the month of the decision date matters; no price history is used.
* The target weight is returned on every monthly call, so the position stays on
  at the end of November (for December) and is closed at the end of December.
* The engine's one forced initial decision (two sessions before 2018-01-01) is
  not a month-end. It falls in December, so the rule gives cash, which is also
  right for the following January.
* The execution lag is handled by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
# Decision months whose following month is September, November or December.
DECISION_MONTHS = (8, 10, 11)
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invested = ctx.date.month in DECISION_MONTHS
        return {TICKER: LONG_WEIGHT if invested else 0.0}
