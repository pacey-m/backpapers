"""Volatility-capped trend following on country equity ETFs.

Paper: Khaybullina, A. (2026), "Machine Learning and Dynamic Risk Allocation in
Trend Following". doi:10.5281/zenodo.22646643
(This is the paper's baseline trend rule, not its machine-learning overlay.)

Rules (meta.json "rules"):
1. Universe: SPY, EWC, EWA, EWG, EWU, EWJ, EWL and EWQ, long only. Each ETF has
   its own sleeve of at most one eighth (12.5%) of NAV. BIL holds the cash.
   ^IRX is a signal input only and always has weight 0.
2. On the last session of each month t, an ETF is eligible if its 252-session
   total return (adjusted close at t divided by the adjusted close 252 sessions
   earlier, minus 1) is strictly greater than the cash return over the same 252
   sessions.
3. Cash return: compound (1 + y/100 x d/365) over the 252 session intervals
   ending at t, where y is the ^IRX close of the session that starts the interval
   (so only yields up to the session before t are used) and d is the number of
   calendar days in the interval (the 365-day basis is our choice).
4. An eligible ETF gets weight (1/8) x min(1, 0.15 / max(0.05, s)), where s is
   the standard deviation of its last 60 daily total returns up to t, annualised
   with the square root of 252 (sample standard deviation and annualisation
   factor are our choice). An ineligible ETF gets weight 0.
5. All capital not allocated to the eight ETFs, from ineligible sleeves and from
   volatility cuts, is held as cash in BIL (BIL as the cash instrument is our
   choice): its weight is 1 minus the sum of the eight ETF weights. It is not
   redistributed to the other ETFs. There is no leverage or shorting.
6. Rebalance monthly, including the BIL position: signals use the month-end
   close, trades execute at the next session's close, and holdings drift until
   the following monthly rebalance.

Implementation notes
* ^IRX is quoted in percent. Missing values are forward-filled onto the ETF
  sessions. Near-zero or negative yields are used as they are.
* The cash return at t uses the yields of sessions t-252 to t-1.
* An ETF without the prices for the 252-session return (253 closes) or for the
  60 daily returns (61 closes) gets weight 0. The divisor stays 8.
* lookback = 260 sessions: 253 are needed, and the extra rows let a missing
  ^IRX value at the start of the window be forward-filled.
* The engine's one forced initial decision is not a month-end; there the latest
  close is used as t.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["SPY", "EWC", "EWA", "EWG", "EWU", "EWJ", "EWL", "EWQ"]
CASH_ETF = "BIL"
YIELD_INDEX = "^IRX"

TREND_SESSIONS = 252
VOL_RETURNS = 60
SLEEVE = 1.0 / 8.0
TARGET_VOL = 0.15
VOL_FLOOR = 0.05
DAYS_PER_YEAR = 365.0
SESSIONS_PER_YEAR = 252.0


class Strategy(BaseStrategy):
    universe = ETFS + [CASH_ETF, YIELD_INDEX]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        if len(prices) > TREND_SESSIONS:
            cash_return = self._cash_return(prices)
            for ticker in ETFS:
                target[ticker] = self._sleeve_weight(prices[ticker], cash_return)
        target[CASH_ETF] = max(0.0, 1.0 - sum(target[ticker] for ticker in ETFS))
        return target

    def _cash_return(self, prices: pd.DataFrame) -> float:
        """Compounded T-bill return over the 252 session intervals ending at t."""
        yields = prices[YIELD_INDEX].ffill().to_numpy(dtype=float)[-(TREND_SESSIONS + 1):]
        dates = prices.index[-(TREND_SESSIONS + 1):]
        days = np.asarray((dates[1:] - dates[:-1]).days, dtype=float)
        # Each interval earns the yield of the session that starts it.
        growth = 1.0 + yields[:-1] / 100.0 * days / DAYS_PER_YEAR
        return float(np.prod(growth)) - 1.0

    def _sleeve_weight(self, close: pd.Series, cash_return: float) -> float:
        """Weight of one ETF: 0 if not eligible, else its volatility-capped sleeve."""
        now = float(close.iloc[-1])
        then = float(close.iloc[-(TREND_SESSIONS + 1)])
        recent = close.iloc[-(VOL_RETURNS + 1):].to_numpy(dtype=float)
        if math.isnan(now) or math.isnan(then) or np.isnan(recent).any():
            return 0.0
        # A NaN cash return (no yield known) makes the comparison False.
        if not now / then - 1.0 > cash_return:
            return 0.0
        daily = recent[1:] / recent[:-1] - 1.0
        vol = float(np.std(daily, ddof=1)) * math.sqrt(SESSIONS_PER_YEAR)
        return SLEEVE * min(1.0, TARGET_VOL / max(VOL_FLOOR, vol))
