"""Saudi equity timing by oil market volatility.

Paper: Alsubaiei, B. J., Calice, G. and Vivian, A. J. (2023), "How does oil
market volatility impact mutual fund performance?", International Review of
Economics & Finance. doi:10.1016/j.iref.2023.08.023
(The timing rule is derived from the paper's finding; see meta.json
"replication".)

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each month.
2. For each calendar month, compute oil volatility as the sample standard
   deviation of BNO's daily simple close-to-close returns dated within that
   month (the first return of a month uses the previous month's last close),
   multiplied by the square root of 252.
3. Take the 24 most recent monthly oil volatility values, including the month
   just ending, and compute their median.
4. If the current month's oil volatility is less than or equal to that median,
   hold 100% of NAV in KSA.
5. If it is above the median, hold 0% in KSA and keep everything in cash. No
   short position is taken.
6. BNO is a signal only and always has weight 0.
7. If fewer than 24 complete monthly volatility values are available, hold cash.
8. By construction the strategy is expected to be out of the market about half
   of the time.

Implementation notes
* Returns are computed before grouping by month, so each month's first return
  uses the previous month's last close.
* The first calendar month in the window is always dropped: the window may cut
  it short, and the close before it is not available to confirm it is complete.
* The engine's one forced initial decision, shortly before the out-of-sample
  start, is not a month-end. There the month to date stands in for the current
  month.
* If KSA has no price on the decision date, hold cash.
* lookback = 540 sessions covers 24 full months (at most about 505 sessions)
  plus the dropped first month. A longer window would not change the signal but
  could delay the backtest start, because KSA only began trading in 2015.
* Rule 8 describes the expected behaviour and needs no code.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "KSA"
SIGNAL = "BNO"
VOL_MONTHS = 24
ANNUALISATION = 252.0


class Strategy(BaseStrategy):
    universe = ["KSA", "BNO"]
    rebalance = "M"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {TRADED: 0.0, SIGNAL: 0.0}
        if pd.isna(prices[TRADED].iloc[-1]):
            return cash

        returns = prices[SIGNAL].dropna().pct_change().dropna()
        monthly_std = returns.groupby(returns.index.to_period("M")).std()
        monthly_vol = (monthly_std.iloc[1:] * math.sqrt(ANNUALISATION)).dropna()
        if len(monthly_vol) < VOL_MONTHS:
            return cash

        recent = monthly_vol.iloc[-VOL_MONTHS:]
        calm = float(recent.iloc[-1]) <= float(recent.median())
        return {TRADED: 1.0 if calm else 0.0, SIGNAL: 0.0}
