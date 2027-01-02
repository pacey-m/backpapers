"""Shorting a commodity future in its weakest calendar month.

Paper: Kosch, R. and Forsberg, R. (2026), "Seasonal Trading in Commodity Futures:
Evidence from Regression and Singular Spectrum Signals". arXiv:2609.12227

Rules (meta.json "rules"):
1. Universe: the front contracts of 15 commodity futures: cocoa (CJ=F), coffee
   (KT=F), WTI crude oil (CL=F), copper (HG=F), cotton (TT=F), gold (GC=F), lean
   hogs (HE=F), heating oil (HO=F), live cattle (LE=F), natural gas (NG=F), sugar
   (YO=F), silver (SI=F), corn (ZC=F), soybeans (ZS=F) and wheat (ZW=F). The list
   is fixed.
2. For each market and calendar month, the monthly simple return runs from the
   open of the month's first session to the close of its last session. The
   regression uses the log return, ln(1 + simple return).
3. Decide on the last session of each month for the coming month. Let m be the
   coming month's calendar month (1-12). The estimation window is the 120 monthly
   log returns ending with the month just completed. A market with fewer than 120
   monthly returns is not eligible (our choice).
4. For each market, run an OLS regression of the 120 returns on a constant and a
   dummy equal to 1 for observations in calendar month m and 0 otherwise. The
   slope beta is the mean return of month m minus the mean return of the other
   eleven months in the window.
5. Compute Newey-West standard errors for beta with a Bartlett kernel and 3 lags
   (max of 1 and floor of 0.75 times 120 to the power one third). The p-value is
   two-sided, from the standard normal distribution, with no small-sample
   correction (our choice).
6. A market is a short candidate only if beta is below 0 and its p-value is 0.10
   or lower.
7. Among the candidates, short only the market with the most negative beta.
8. If there is no candidate, hold no position for the month; cash earns nothing.
9. The selected market gets a weight of -1.0 (short notional equal to 100% of
   NAV), reset to that size at each monthly rebalance and held until the next
   one. All other weights are 0.

Implementation notes
* A month's log return is ln(last close / first open) on the back-adjusted
  series. If the first session's open is missing or not positive, the previous
  month's last close is used instead.
* The first month of the data is dropped if the data starts after the 7th
  calendar day of that month.
* All past data is requested (expanding) so that the 120 months are always whole
  calendar months. The engine's history starts on the first session on which
  every market is priced, so all markets share the same start.
* The engine's forced first decision is usually not a month-end. There the
  unfinished month is left out of the window and m is the current calendar month.
* A market with any missing return in its window, or a non-positive variance
  estimate for beta, is skipped. An exact tie in beta goes to the market listed
  first in the universe.
* lookback = 2500 sessions is a little under 120 months; with fewer than 120
  completed monthly returns nothing is held.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_MONTHS = 120
NW_LAGS = 3
MAX_P_VALUE = 0.10
SHORT_WEIGHT = -1.0
LAST_FIRST_DAY = 7


def _monthly_log_returns(prices: pd.DataFrame, opens: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Log returns (months x markets), first open to last close, and each row's calendar month."""
    periods = prices.index.to_period("M")
    first = ~periods.duplicated(keep="first")
    last = ~periods.duplicated(keep="last")
    first_open = opens.to_numpy(dtype=float)[first]
    last_close = prices.to_numpy(dtype=float)[last]
    last_close = np.where(last_close > 0.0, last_close, np.nan)
    previous_close = np.vstack([np.full((1, last_close.shape[1]), np.nan), last_close[:-1]])
    start = np.where(first_open > 0.0, first_open, previous_close)
    returns = np.log(last_close / start)
    months = np.asarray(periods[first].month)
    if prices.index[0].day > LAST_FIRST_DAY:
        return returns[1:], months[1:]
    return returns, months


def _dummy_regression(returns: np.ndarray, dummy: np.ndarray) -> tuple[float, float] | None:
    """OLS slope on the month dummy and its two-sided Newey-West p-value."""
    x = np.column_stack([np.ones(len(returns)), dummy])
    xtx_inv = np.linalg.inv(x.T @ x)
    coef = xtx_inv @ (x.T @ returns)
    scores = x * (returns - x @ coef)[:, None]
    s = scores.T @ scores
    for lag in range(1, NW_LAGS + 1):
        cross = scores[lag:].T @ scores[:-lag]
        s = s + (1.0 - lag / (NW_LAGS + 1.0)) * (cross + cross.T)
    variance = float((xtx_inv @ s @ xtx_inv)[1, 1])
    if not variance > 0.0:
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
    lookback = 2500
    expanding = True
    fields = ["open"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        returns, months = _monthly_log_returns(prices, ctx.bars["open"])
        if ctx.is_month_end:
            coming_month = ctx.date.month % 12 + 1
        else:
            returns, months = returns[:-1], months[:-1]
            coming_month = ctx.date.month
        if len(returns) < WINDOW_MONTHS:
            return target
        returns = returns[-WINDOW_MONTHS:]
        dummy = (months[-WINDOW_MONTHS:] == coming_month).astype(float)

        selected = None
        lowest_beta = 0.0
        for ticker in self.universe:
            series = returns[:, prices.columns.get_loc(ticker)]
            if not np.isfinite(series).all():
                continue
            result = _dummy_regression(series, dummy)
            if result is None:
                continue
            beta, p_value = result
            if p_value <= MAX_P_VALUE and beta < lowest_beta:
                selected, lowest_beta = ticker, beta

        if selected is not None:
            target[selected] = SHORT_WEIGHT
        return target
