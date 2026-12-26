"""Volatility-managed non-equity futures with real-time scaling.

Paper: Liu, F., Tang, X. and Zhou, G. (2019), "Volatility-Managed Portfolio:
Does It Really Work?", The Journal of Portfolio Management.
doi:10.3905/jpm.2019.1.107

Rules (meta.json "rules"):
1. Trade nine futures long only: ZN=F, ZB=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F,
   6J=F. Decide at the last session of each month using only data up to and
   including that day.
2. For each market, compute daily simple returns from the settlement prices. For
   each calendar month in the available history, compute the realised variance as
   the mean squared deviation of that month's daily returns from their own monthly
   mean. A month is valid only if it has at least 15 daily returns. Ignore the
   first calendar month of the history window, which may be partial.
3. For each market, compute monthly returns from one month-end close to the next.
   Pair each month's return with the realised variance of the month before it,
   using only pairs in which both months are complete and valid. The latest pair
   is the just-ended month's return with the previous month's variance.
4. For each market, set the scaling constant c to the standard deviation of the
   paired monthly returns divided by the standard deviation of those same returns
   each divided by its prior-month variance. Both use the sample standard
   deviation over all pairs in the history window (about 700 sessions at most).
   This uses no future data.
5. The market's exposure multiplier is c divided by the realised variance of the
   month just ended.
6. Each market's target weight is one ninth times its multiplier. A market with
   fewer than 24 valid pairs, or a missing or zero variance for the month just
   ended, gets weight 0, and the other markets keep their one-ninth slices.
7. If the sum of the weights exceeds 2.0, scale all weights down proportionally so
   that the sum equals 2.0. No other cap applies and no position is ever short.
8. Hold the weights until the next month-end. Positions are almost always open,
   since the rule changes their size rather than leaving the market.

Implementation notes
* Each market's returns are computed on its own non-missing prices; non-finite
  returns are dropped.
* The decision date's month counts as complete, because decisions are made on its
  last session. The engine's one forced initial decision is not a month-end;
  there the month to date stands in for the month just ended (it still needs 15
  daily returns).
* Within-month variance uses ddof=0; the two standard deviations in c use ddof=1.
  A market with a zero or non-finite standard deviation gets weight 0.
* lookback = 700 sessions (about 33 months).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["ZN=F", "ZB=F", "CL=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "6E=F", "6J=F"]
MIN_DAYS_PER_MONTH = 15
MIN_PAIRS = 24
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        first_month = prices.index[0].to_period("M")
        current_month = ctx.date.to_period("M")
        slice_size = 1.0 / len(self.universe)

        target = {
            t: slice_size * self._multiplier(prices[t], first_month, current_month)
            for t in self.universe
        }
        gross = sum(target.values())
        if gross > MAX_GROSS:
            target = {t: w * MAX_GROSS / gross for t, w in target.items()}
        return target

    def _multiplier(
        self, series: pd.Series, first_month: pd.Period, current_month: pd.Period
    ) -> float:
        """c / (realised variance of the month just ended), or 0 if unavailable."""
        close = series.dropna()
        daily = close.pct_change()
        daily = daily[np.isfinite(daily)]
        if daily.empty:
            return 0.0

        by_month = daily.groupby(daily.index.to_period("M"))
        count = by_month.count()
        variance = by_month.var(ddof=0)
        valid_var = variance[(count >= MIN_DAYS_PER_MONTH) & (variance.index != first_month)]
        if current_month not in valid_var.index:
            return 0.0
        last_var = float(valid_var[current_month])
        if not np.isfinite(last_var) or last_var <= 0.0:
            return 0.0

        monthly_ret = close.groupby(close.index.to_period("M")).last().pct_change()
        prior_var = pd.Series(valid_var.to_numpy(), index=valid_var.index + 1)
        months = valid_var.index.intersection(prior_var.index)
        returns = monthly_ret.reindex(months)
        returns = returns[np.isfinite(returns)]
        if len(returns) < MIN_PAIRS:
            return 0.0

        scaled = returns / prior_var.reindex(returns.index)
        raw_std = float(returns.std(ddof=1))
        scaled_std = float(scaled.std(ddof=1))
        if not np.isfinite(raw_std) or not np.isfinite(scaled_std):
            return 0.0
        if raw_std <= 0.0 or scaled_std <= 0.0:
            return 0.0

        return float(raw_std / scaled_std / last_var)
