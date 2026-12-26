"""Volatility-managed stock market without look-ahead bias.

Paper: Liu, F., Tang, X. and Zhou, G. (2019), "Volatility-Managed Portfolio:
Does It Really Work?", The Journal of Portfolio Management.
doi:10.3905/jpm.2019.1.107

Rules (meta.json "rules"):
1. Decide at the last session of each month using SPY adjusted daily closes up
   to and including that day.
2. Group the daily simple returns by calendar month. Use only months with at
   least 15 daily returns in the available price window.
3. For each month m, compute the realised variance V(m) as the sum of squared
   deviations of that month's daily returns from their monthly mean, multiplied
   by 22 divided by the number of daily returns in the month.
4. For each month m, compute the monthly return R(m) by compounding its daily
   returns.
5. Form all pairs of consecutive months available, including the month just
   ended as the last return month: the unmanaged return R(m+1) and the raw
   managed return R(m+1) / V(m).
6. Set the scaling constant c to the standard deviation of the unmanaged returns
   divided by the standard deviation of the raw managed returns, both over these
   pairs. Only past data enter c, and it is re-estimated every month.
7. Set the SPY weight to c / V(t), where V(t) is the realised variance of the
   month just ended. Cap the weight at 2.0; it is never negative.
8. If fewer than 12 pairs are available, hold no position.
9. Capital not invested in SPY stays in cash; a weight above 1.0 is financed
   with borrowed cash.
10. The strategy is always long the market and only changes size: it is not
    expected to leave the market entirely at any time.

Implementation notes
* lookback = 700 sessions (about 32 months), so c is estimated over that rolling
  window, not over an expanding history.
* The first daily return in the window is undefined and is dropped. A partial
  first month is used only if it still has at least 15 returns.
* Both standard deviations are sample standard deviations (ddof=1).
* "Month just ended" is the calendar month of the decision date. The engine's
  one forced initial decision, two sessions before OOS_START, is not a
  month-end; there the month to date stands in for it.
* No position is held if the current month has fewer than 15 returns, V(t) is
  zero or not finite, or the raw managed returns have no dispersion.
* A pair whose V(m) is zero is skipped, since R(m+1) / V(m) is undefined.
* Rules 9 and 10 need no code: the engine handles cash and borrowing, and the
  weight c / V(t) is positive whenever it is defined.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_DAYS = 15
VARIANCE_DAYS = 22
MIN_PAIRS = 12
MAX_WEIGHT = 2.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0}
        daily = prices["SPY"].pct_change().dropna()
        months = daily.index.to_period("M")

        count = daily.groupby(months).count()
        full = count >= MIN_DAYS
        # Population variance times 22 = sum of squared deviations * 22 / n.
        variance = (daily.groupby(months).var(ddof=0) * VARIANCE_DAYS)[full]
        returns = ((1.0 + daily).groupby(months).prod() - 1.0)[full]

        current = prices.index[-1].to_period("M")
        if current not in variance.index:
            return flat
        current_var = float(variance[current])
        if not math.isfinite(current_var) or current_var <= 0.0:
            return flat

        # V of the calendar month before each return month (NaN if not usable).
        previous_var = variance.reindex(returns.index - 1).to_numpy()
        pairs = pd.DataFrame(
            {"unmanaged": returns.to_numpy(), "previous_var": previous_var},
            index=returns.index,
        ).dropna()
        pairs = pairs[pairs["previous_var"] > 0.0]
        if len(pairs) < MIN_PAIRS:
            return flat

        managed = pairs["unmanaged"] / pairs["previous_var"]
        managed_std = float(managed.std(ddof=1))
        if not math.isfinite(managed_std) or managed_std <= 0.0:
            return flat
        scale = float(pairs["unmanaged"].std(ddof=1)) / managed_std

        weight = scale / current_var
        if not math.isfinite(weight):
            return flat
        return {"SPY": float(min(max(weight, 0.0), MAX_WEIGHT))}
