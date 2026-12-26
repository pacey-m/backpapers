"""Large-draw spillover between EUR/USD and GBP/USD.

Paper: Schwill, S. (2018), "Entropy Analysis of Financial Time Series",
arXiv:1807.09423. The thesis tests no trading rule; this one is built from its
finding of information flow between large draws.

Rules (meta.json "rules"):
1. Decide every weekday on daily closes. There are two independent legs: EUR/USD
   is the leader for a position in GBP/USD, and GBP/USD is the leader for a
   position in EUR/USD.
2. For each leader, take its last 500 daily log returns up to and including
   today. If fewer than 500 are available, the leg that depends on it is flat.
3. Split those returns into draws: a draw is a maximal unbroken run of returns
   with the same sign, and its value is the sum of its log returns. A zero return
   neither ends a run nor changes its value.
4. Thresholds: take the signed values of all completed draws in the window,
   pooling drawdowns (negative) and drawups (positive). Leave out the first run
   in the window (it may be cut off) and the run still in progress today. The
   lower threshold is the 5% quantile of these values and the upper threshold is
   the 95% quantile.
5. For each day u, the running draw value is the sum of the log returns of the
   run in progress from its start up to u, using only returns up to u.
6. Day u gives a signal of +1 if the leader's running draw value on u is at or
   above the upper threshold, -1 if it is at or below the lower threshold, and no
   signal otherwise. The thresholds computed today are used for all days
   examined.
7. Look at the last 4 weekdays including today. The follower's position takes the
   sign of the most recent signal among them. If none of the 4 days has a signal,
   the follower's position is zero.
8. Each leg has a weight of +0.5, -0.5 or 0 of NAV, so gross exposure is at most
   1. Unused capital stays in cash. Both legs are expected to be flat most of the
   time.

Implementation notes
* Missing prices are dropped before the log returns are computed.
* A new run starts when a non-zero return has the opposite sign to the last
  non-zero return. Zero returns belong to the current run; leading zeros belong
  to the first run.
* Quantiles use numpy's default linear interpolation.
* The full target weights are returned every day, so a position closes as soon as
  the 4-day window holds no signal.
* lookback = 510 weekdays: 501 prices give the 500 returns, plus a small margin.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_WINDOW = 500
LOWER_QUANTILE = 0.05
UPPER_QUANTILE = 0.95
SIGNAL_DAYS = 4
LEG_WEIGHT = 0.5
# (leader, follower)
LEGS = (("EUR_USD", "GBP_USD"), ("GBP_USD", "EUR_USD"))


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD"]
    rebalance = "D"
    lookback = 510

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {
            follower: LEG_WEIGHT * self._signal(prices[leader])
            for leader, follower in LEGS
        }

    def _signal(self, leader: pd.Series) -> float:
        """+1, -1 or 0: the most recent large-draw signal of the leader."""
        returns = np.log(leader.dropna()).diff().dropna()
        if len(returns) < RETURN_WINDOW:
            return 0.0
        returns = returns.iloc[-RETURN_WINDOW:]

        last_sign = np.sign(returns).replace(0.0, np.nan).ffill()
        previous_sign = last_sign.shift()
        run_id = (previous_sign.notna() & (last_sign != previous_sign)).cumsum()

        # Leave out the first run (may be cut off) and the run still in progress.
        completed = returns.groupby(run_id).sum().iloc[1:-1]
        if completed.empty:
            return 0.0
        lower, upper = np.quantile(completed.to_numpy(), [LOWER_QUANTILE, UPPER_QUANTILE])

        running = returns.groupby(run_id).cumsum()
        for value in running.iloc[-SIGNAL_DAYS:].to_numpy()[::-1]:
            if value >= upper:
                return 1.0
            if value <= lower:
                return -1.0
        return 0.0
