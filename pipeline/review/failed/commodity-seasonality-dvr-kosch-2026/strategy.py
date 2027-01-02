"""Commodity month-of-year regression, best single future (long only).

Paper: Kosch, R. and Forsberg, R. (2026), "Seasonal Trading in Commodity
Futures: Evidence from Regression and Singular Spectrum Signals".
arXiv:2609.12227

Rules (meta.json "rules"):
1. Universe: 15 commodity futures (cocoa CJ=F, coffee KT=F, WTI crude CL=F,
   copper HG=F, cotton TT=F, gold GC=F, lean hogs HE=F, heating oil HO=F, live
   cattle LE=F, natural gas NG=F, sugar YO=F, silver SI=F, corn ZC=F, soybeans
   ZS=F, wheat ZW=F). The portfolio is reviewed on the last session of each month.
2. For each market and each calendar month, compute the monthly simple return
   R = (close of the month's last session / open of the month's first session) - 1,
   and convert it to a log return ln(1 + R). The move from the previous month's
   last close to this month's first open is not part of the return. If the open or
   close is missing on that session, use the first session of the month with a
   valid open, or the last with a valid close.
3. The estimation window is the latest 120 monthly log returns, ending with the
   month that closes on the decision date. A market with fewer than 120 monthly
   returns is left out of that month's ranking.
4. Let m be the calendar month that starts after the decision date. For each
   market, regress by OLS the 120 log returns on a constant and a dummy that is 1
   for observations in calendar month m and 0 otherwise. The dummy coefficient
   beta is the market's score.
5. Compute the standard error of beta with the Newey-West HAC estimator, Bartlett
   kernel, 3 lags, lag weights 0.75, 0.50 and 0.25, without a small-sample
   correction. The two-sided p-value of beta / standard error is taken from the
   standard normal distribution.
6. A market is eligible only if beta > 0 and the p-value is 0.10 or lower.
7. Hold a long position in the single eligible market with the highest beta.
   Ties go to the first market in the universe list.
8. If no market is eligible, hold nothing for the month (all cash).
9. The selected future gets a notional weight of +1.0 (100% of NAV) and all others
   0. The position is held for one month until the next month-end decision.

Implementation notes
* Monthly returns use the daily opens (ctx.bars["open"]) and settlement closes of
  the same back-adjusted series, only as ratios.
* The first calendar month in the window may be only partly covered, so it is
  always dropped. lookback = 2545 sessions is enough for 120 complete months
  after dropping it (and after dropping an unfinished current month).
* A market is skipped if any month in its window is missing or has a ratio
  last close / first open that is not positive, or if the standard error is zero
  or not finite.
* The engine's one forced initial decision may not be a month-end. There the
  unfinished month is left out and m is the current month, i.e. the choice of the
  previous month-end decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_MONTHS = 120
NW_LAGS = 3
MAX_P_VALUE = 0.10
WEIGHT = 1.0


def seasonal_test(returns: np.ndarray, dummy: np.ndarray) -> tuple[float, float] | None:
    """OLS of returns on [1, dummy]: (beta, two-sided Newey-West p-value), or None."""
    x = np.column_stack([np.ones(len(returns)), dummy])
    xtx = x.T @ x
    coef = np.linalg.solve(xtx, x.T @ returns)
    u = x * (returns - x @ coef)[:, None]
    s = u.T @ u
    for lag in range(1, NW_LAGS + 1):
        gamma = u[lag:].T @ u[:-lag]
        s = s + (1.0 - lag / (NW_LAGS + 1)) * (gamma + gamma.T)
    inverse = np.linalg.inv(xtx)
    variance = float((inverse @ s @ inverse)[1, 1])
    if not math.isfinite(variance) or variance <= 0.0:
        return None
    beta = float(coef[1])
    p_value = math.erfc(abs(beta / math.sqrt(variance)) / math.sqrt(2.0))
    return beta, p_value


class Strategy(BaseStrategy):
    universe = [
        "CJ=F", "KT=F", "CL=F", "HG=F", "TT=F", "GC=F", "HE=F", "HO=F",
        "LE=F", "NG=F", "YO=F", "SI=F", "ZC=F", "ZS=F", "ZW=F",
    ]
    rebalance = "M"
    lookback = 2545
    fields = ["open"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        months = prices.index.to_period("M")
        first_open = ctx.bars["open"].groupby(months).first()
        last_close = prices.groupby(months).last()
        ratio = last_close / first_open
        log_returns = np.log(ratio.where((ratio > 0.0) & (ratio < np.inf)))

        # Drop the window's first month (possibly partial) and an unfinished current month.
        log_returns = log_returns.iloc[1:]
        if ctx.is_month_end:
            next_month = ctx.date.month % 12 + 1
        else:
            log_returns = log_returns.iloc[:-1]
            next_month = ctx.date.month
        if len(log_returns) < WINDOW_MONTHS:
            return target

        window = log_returns.iloc[-WINDOW_MONTHS:]
        dummy = (window.index.month == next_month).astype(float)

        best_ticker = None
        best_beta = 0.0
        for ticker in self.universe:
            returns = window[ticker].to_numpy(dtype=float)
            if not np.isfinite(returns).all():
                continue
            result = seasonal_test(returns, np.asarray(dummy))
            if result is None:
                continue
            beta, p_value = result
            # Strictly greater: ties stay with the earlier market in the universe list.
            if beta > best_beta and p_value <= MAX_P_VALUE:
                best_ticker, best_beta = ticker, beta

        if best_ticker is not None:
            target[best_ticker] = WEIGHT
        return target
