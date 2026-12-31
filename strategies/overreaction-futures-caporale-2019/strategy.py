"""Overreaction-count fair value on commodity and bond futures.

Paper: Caporale, G. M. and Plastun, A. (2019), "On stock price overreactions:
frequency, seasonality and information content", Journal of Applied Economics
22(1), 602-621. doi:10.2139/ssrn.3198485

Rules (meta.json "rules"):
1. Trade five futures (CL=F, GC=F, HG=F, ZC=F, ZN=F), deciding at the last
   session of each month. Each market is treated separately and has a fixed
   slice of 20% of NAV (equal slices are our choice).
2. For each market, compute daily log returns from consecutive closes,
   r_t = ln(P_t / P_t-1). The estimation window is every complete calendar month
   of daily returns in the history available on the decision date, including the
   month just ending (trailing window is our choice). Require at least 24
   complete months, otherwise the market's weight is 0 (our choice).
3. Set the market's negative-overreaction threshold to the 10th percentile of all
   daily log returns in the estimation window, so that about one day in ten
   counts as a large down day (reading the paper's 10% criterion as a 10% tail,
   and estimating it per market, is our choice).
4. For every month m in the window, count OF_m, the number of days in that month
   with a daily log return less than or equal to the threshold. Positive
   overreactions are not used.
5. Using all months in the window, run an ordinary least squares regression of
   the monthly log return R_m (log of the month's last close over the previous
   month's last close) on an intercept and OF_m of the same month:
   R_m = a + b * OF_m. Use the estimated a and b as they come out, whatever their
   sign. If OF_m does not vary across months, the weight is 0.
6. For the month just ending (month T), the model-implied fair price is the
   previous month-end close times exp(a + b * OF_T).
7. If the fair price is above the current month-end close (equivalently
   R_T < a + b * OF_T), hold +20% of NAV notional in that market until the next
   month-end decision; otherwise hold 0. There are no short positions (the paper
   only states the buy side; the one-month holding period is our choice). Each
   market is expected to be out roughly half of the time.

Implementation notes
* The first calendar month in the window is dropped: it may be partial and has no
  previous month-end close. Every later month therefore has the previous month's
  last close for its first daily return and for R_m.
* R_m is the sum of the month's daily log returns, which equals the log of the
  month's last close over the previous month's last close.
* The percentile uses numpy's default linear interpolation over the daily returns
  of exactly the months used in the regression.
* The decision date's month is month T and counts as complete. The engine's one
  forced initial decision, before OOS_START, may not be a month-end; there the
  month to date stands in for month T.
* Missing prices are skipped market by market.
* lookback = 700 sessions (about 33 months). Prices are back-adjusted, so only
  price ratios are used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
TAIL_PERCENTILE = 10.0
MIN_MONTHS = 24


class Strategy(BaseStrategy):
    universe = ["CL=F", "GC=F", "HG=F", "ZC=F", "ZN=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: (SLICE if self._below_fair_value(prices[t]) else 0.0) for t in self.universe}

    def _below_fair_value(self, closes: pd.Series) -> bool:
        """True if the latest month's return is below the one implied by its down days."""
        series = closes[closes > 0.0]
        if len(series) < 2:
            return False

        daily = np.log(series).diff().iloc[1:]
        first_month = series.index[0].to_period("M")
        daily = daily[daily.index.to_period("M") != first_month]
        months = daily.index.to_period("M")
        if months.nunique() < MIN_MONTHS:
            return False

        threshold = float(np.percentile(daily.to_numpy(), TAIL_PERCENTILE))
        count = (daily <= threshold).groupby(months).sum().to_numpy(dtype=float)
        monthly = daily.groupby(months).sum().to_numpy(dtype=float)
        if count.max() == count.min():
            return False

        count_dev = count - count.mean()
        slope = float((count_dev * (monthly - monthly.mean())).sum() / (count_dev ** 2).sum())
        intercept = float(monthly.mean() - slope * count.mean())
        return bool(monthly[-1] < intercept + slope * count[-1])
