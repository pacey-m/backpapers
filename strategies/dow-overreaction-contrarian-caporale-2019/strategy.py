"""Dow fair value from the frequency of negative overreactions.

Paper: Caporale, G. M. and Plastun, A. (2019), "On stock price overreactions:
frequency, seasonality and information content", Journal of Applied Economics
22(1), 602-621. doi:10.2139/ssrn.3198485

Rules (meta.json "rules"):
1. The market is the Dow Jones Industrial Average. The signal uses daily closes
   of ^DJI and the position is taken in DIA.
2. Each day's return is the natural log of that day's close divided by the
   previous session's close.
3. A negative overreaction is a day with a log return of -0.01 or lower (our
   reading of the paper's count tables; its text states -0.005, which does not
   match the counts behind its equation). This threshold is fixed and never
   re-estimated.
4. On the last session of each month, count the negative overreactions among all
   sessions of that calendar month (N). The first session's return is measured
   from the previous month's last close.
5. The model's log return for that month is 0.011 - 0.002 * N. The fair value of
   the index is the previous month-end close times exp(0.011 - 0.002 * N). Both
   coefficients are fixed.
6. If the fair value is above the current month-end close (equivalently, the
   month's log return is below 0.011 - 0.002 * N), hold 100% of NAV in DIA for
   the next month. Otherwise hold no position (our choice: the authors only say
   when to buy, and the monthly timing and holding period are ours). The
   strategy is expected to be out of the market about half the time (our
   estimate).

Implementation notes
* ^DJI is used only for the signal; it is never given a weight.
* Daily log returns are computed on the whole window before selecting the
  decision month, so the month's first return uses the previous month's last
  close. The inequality in rule 6 is strict.
* If the previous month-end close or any ^DJI close needed for the month is
  missing, the DIA weight is zero.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end. There the rule is applied to the month to date.
* lookback = 40 sessions covers a full month plus the previous month-end close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^DJI"
TRADED = "DIA"
THRESHOLD = -0.01
INTERCEPT = 0.011
SLOPE = -0.002


class Strategy(BaseStrategy):
    universe = ["DIA", "^DJI"]
    rebalance = "M"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        index_close = prices[SIGNAL]
        log_returns = np.log(index_close / index_close.shift(1))

        months = prices.index.to_period("M")
        current = ctx.date.to_period("M")
        in_month = months == current
        previous = index_close[months < current]
        month_returns = log_returns[in_month]

        if previous.empty or month_returns.empty or month_returns.isna().any():
            return {TRADED: 0.0}

        overreactions = int((month_returns <= THRESHOLD).sum())
        month_return = math.log(float(index_close[in_month].iloc[-1]) / float(previous.iloc[-1]))
        model_return = INTERCEPT + SLOPE * overreactions

        return {TRADED: 1.0 if month_return < model_return else 0.0}
