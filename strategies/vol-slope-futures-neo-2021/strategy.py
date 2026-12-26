"""Volatility-slope timing across futures markets.

Paper: Neo, P. L. and Tee, C. W. (2021), "Volatility Timing under Low-Volatility
Strategy", The Journal of Portfolio Management. doi:10.3905/jpm.2021.1.293

Rules (meta.json "rules"):
1. Decide on the last session of each month. All returns are daily simple returns
   of the back-adjusted futures series.
2. A contract is eligible at a given month-end if it has at least 252 daily
   returns up to and including that date. Its volatility is the standard
   deviation of its last 252 daily returns.
3. Signal groups: take the last session of the previous month. Using only data up
   to that date, sort the eligible contracts from lowest to highest volatility
   and split them into five groups as equal in size as possible (4 each when all
   20 are eligible; any extra contracts go to the lower-volatility groups first).
   Group 1 is the calmest and group 5 the most volatile.
4. Group returns: for each contract, compute its compounded return from the last
   session of the previous month to the current month-end. Each group's return is
   the equal-weighted average of its contracts' returns.
5. Slope test: run an ordinary least-squares regression with an intercept of the
   five group returns on the group rank 1, 2, 3, 4, 5. Compute the slope's
   t-statistic with 3 degrees of freedom. The market state is 'aggressive' only if
   the slope is positive and the t-statistic exceeds 2.353 (one-sided 5% level).
6. Position groups: using data up to the current month-end, sort the eligible
   contracts again by 252-session volatility and form five groups in the same way.
7. If the state is aggressive, go long group 5 (high volatility) and short group 1
   (low volatility). Otherwise go long group 1 and short group 5.
8. Risk scaling: for each of the two legs, build the daily return series of its
   equal-weighted basket over the last 63 sessions and annualise its standard
   deviation with the square root of 252. The leg's gross notional is 5% divided
   by that volatility.
9. If the two legs' notionals add to more than 2.0, multiply both by the same
   factor so that they add to 2.0, which keeps their risk equal.
10. Split each leg's notional equally among its contracts, positive for the long
    leg and negative for the short leg. Contracts in groups 2 to 4, and ineligible
    contracts, get zero weight. Hold until the next month-end.

Implementation notes
* The previous month-end is the last session in the window whose calendar month
  is earlier than the decision date's month. The decision date is the last row.
  (At the engine's forced initial decision, which need not be a month-end, the
  latest close stands in for the current month-end.)
* Standard deviations are sample standard deviations (ddof=1).
* Volatility ties are broken alphabetically by ticker.
* A contract needs a price at the decision date to be used, and one in the signal
  groups also needs a price at the previous month-end. Missing history is not
  filled.
* If fewer than 10 contracts are eligible at either formation date, or a leg's
  volatility is zero or undefined, all weights are zero.
* If the regression's standard error is zero, the state is aggressive when the
  slope is positive.
* lookback = 280 sessions covers the 253 prices needed at the previous month-end
  plus up to 23 sessions of the current month.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 252
SCALE_WINDOW = 63
N_GROUPS = 5
MIN_ELIGIBLE = 10
T_CRITICAL = 2.353
LEG_VOL = 0.05
MAX_GROSS = 2.0
PERIODS_PER_YEAR = 252.0


def _volatility_groups(returns: pd.DataFrame, candidates: list[str]) -> list[list[str]]:
    """Five groups from calmest to most volatile; empty if too few are eligible."""
    vols: dict[str, float] = {}
    for ticker in candidates:
        history = returns[ticker].dropna()
        if len(history) >= VOL_WINDOW:
            vols[ticker] = float(history.iloc[-VOL_WINDOW:].std())
    if len(vols) < MIN_ELIGIBLE:
        return []
    ordered = sorted(vols, key=lambda t: (vols[t], t))
    splits = np.array_split(np.arange(len(ordered)), N_GROUPS)
    return [[ordered[int(i)] for i in split] for split in splits]


def _is_aggressive(group_returns: list[float]) -> bool:
    """One-sided t-test for a positive slope of group return on group rank."""
    y = np.array(group_returns, dtype=float)
    x = np.arange(1, N_GROUPS + 1, dtype=float)
    dx = x - x.mean()
    sxx = float((dx ** 2).sum())
    slope = float((dx * y).sum()) / sxx
    if slope <= 0.0:
        return False
    residuals = y - y.mean() - slope * dx
    std_error = math.sqrt(float((residuals ** 2).sum()) / (N_GROUPS - 2) / sxx)
    if std_error == 0.0:
        return True
    return slope / std_error > T_CRITICAL


def _leg_notional(returns: pd.DataFrame, leg: list[str]) -> float:
    """Gross notional giving the leg's basket the target volatility; 0 if undefined."""
    basket = returns[leg].iloc[-SCALE_WINDOW:].mean(axis=1)
    vol = float(basket.std()) * math.sqrt(PERIODS_PER_YEAR)
    if not math.isfinite(vol) or vol <= 0.0:
        return 0.0
    return LEG_VOL / vol


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F",
        "ZN=F", "ZB=F",
        "CL=F", "NG=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
    ]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        months = prices.index.to_period("M")
        earlier = prices.index[months < months[-1]]
        if len(earlier) == 0:
            return flat
        prev_end = earlier[-1]

        returns = prices / prices.shift(1) - 1.0
        now_close = prices.iloc[-1]
        prev_close = prices.loc[prev_end]

        # Signal: groups formed at the previous month-end, returns over this month.
        signal_candidates = [
            t for t in self.universe
            if pd.notna(prev_close[t]) and pd.notna(now_close[t])
        ]
        signal_groups = _volatility_groups(returns.loc[:prev_end], signal_candidates)

        # Positions: groups formed at the current month-end.
        position_candidates = [t for t in self.universe if pd.notna(now_close[t])]
        position_groups = _volatility_groups(returns, position_candidates)

        if not signal_groups or not position_groups:
            return flat

        month_return = now_close / prev_close - 1.0
        group_returns = [float(month_return[group].mean()) for group in signal_groups]

        calm, volatile = position_groups[0], position_groups[-1]
        if _is_aggressive(group_returns):
            long_leg, short_leg = volatile, calm
        else:
            long_leg, short_leg = calm, volatile

        long_notional = _leg_notional(returns, long_leg)
        short_notional = _leg_notional(returns, short_leg)
        if long_notional <= 0.0 or short_notional <= 0.0:
            return flat

        total = long_notional + short_notional
        if total > MAX_GROSS:
            # The tiny margin keeps floating-point rounding from breaching the cap.
            factor = (MAX_GROSS - 1e-12) / total
            long_notional *= factor
            short_notional *= factor

        target = dict(flat)
        for ticker in long_leg:
            target[ticker] = float(long_notional / len(long_leg))
        for ticker in short_leg:
            target[ticker] = float(-short_notional / len(short_leg))
        return target
