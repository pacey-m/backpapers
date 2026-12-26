"""Trading gradually toward an aim portfolio with frictions (commodity futures).

Paper: Garleanu, N. B. and Pedersen, L. H. (2016), "Dynamic portfolio choice with
frictions", Journal of Economic Theory. doi:10.1016/j.jet.2016.06.001

Rules (meta.json "rules"):
1. Trade ten futures (CL=F, HO=F, NG=F, GC=F, SI=F, HG=F, PL=F, KT=F, YO=F,
   CJ=F), long or short, deciding every session. All returns are daily simple
   returns of the back-adjusted futures series.
2. For each market and each day t, the daily volatility sigma is the standard
   deviation of the last 60 daily returns, and the annualised volatility is sigma
   times the square root of 252.
3. Fast signal: the sum of the last 5 daily returns (ending at t) divided by
   sigma times the square root of 5.
4. Slow momentum signal: the sum of the last 252 daily returns (ending at t)
   divided by sigma times the square root of 252.
5. Long-term reversal signal: minus the sum of the 248 daily returns that precede
   those last 252 (from 500 to 253 sessions before t, counting back 500 returns in
   total), divided by sigma times the square root of 248.
6. Clip each of the three signals to the range -2 to +2.
7. Discount each signal by its persistence with the factor 1 / (1 + phi / 0.05),
   where 0.05 is the daily trading rate and phi is the assumed daily decay speed:
   phi = 0.2 for the fast signal, 1/252 for momentum and 1/500 for reversal. This
   gives factors of 0.200, about 0.926 and about 0.962.
8. The combined score of a market is the sum of the discounted signals divided by
   the sum of the three factors.
9. The aim weight of a market on day t is score times (0.40 / annualised
   volatility) divided by the number of markets with enough data on that day.
10. Do not jump to the aim. The position follows
    x(t) = 0.95 * x(t-1) + 0.05 * aim(t). On each decision date, rebuild it by
    starting from x = 0 and applying this recursion over the last 150 sessions,
    ending with the decision date.
11. The target weights are x on the decision date. If the sum of absolute weights
    exceeds 2, scale all weights down proportionally so that it equals 2. Capital
    not used earns nothing.

Implementation notes
* The standard deviation is the sample standard deviation (ddof = 1).
* A market has "enough data" on day t once it has 500 daily returns up to t.
  Without them its aim is 0 and it is not counted in the divisor.
* A market with enough data but a zero or undefined sigma has an aim of 0; it
  still counts in the divisor.
* Prices are forward-filled before computing returns, so an isolated missing
  price gives a 0 return that day and the whole move on the next priced day.
* lookback = 650 rows: the first of the 150 recursion sessions needs 500 returns
  (501 prices), followed by 149 more sessions.
* The position x is rebuilt from prices on every call; current holdings are not
  used. Weights for all ten markets are returned on every decision date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
FAST_WINDOW = 5
SLOW_WINDOW = 252
REVERSAL_WINDOW = 248
MIN_RETURNS = 500
SIGNAL_CLIP = 2.0
TRADE_RATE = 0.05
PHI_FAST = 0.2
PHI_SLOW = 1.0 / 252.0
PHI_REVERSAL = 1.0 / 500.0
TARGET_VOL = 0.40
RECURSION_SESSIONS = 150
MAX_GROSS = 2.0
DAYS_PER_YEAR = 252


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "HO=F", "NG=F", "GC=F", "SI=F",
        "HG=F", "PL=F", "KT=F", "YO=F", "CJ=F",
    ]
    rebalance = "D"
    lookback = 650

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[self.universe].ffill().pct_change(fill_method=None)
        aim = self._aim(returns)

        position = np.zeros(len(self.universe))
        for target in aim.iloc[-RECURSION_SESSIONS:].to_numpy():
            position = (1.0 - TRADE_RATE) * position + TRADE_RATE * target

        gross = float(np.abs(position).sum())
        if gross > MAX_GROSS:
            position = position * (MAX_GROSS / gross)
        return {t: float(w) for t, w in zip(self.universe, position)}

    def _aim(self, returns: pd.DataFrame) -> pd.DataFrame:
        """Aim weight of every market on every day of the window."""
        sigma = returns.rolling(VOL_WINDOW).std()
        sigma = sigma.where(sigma > 0.0)

        fast = returns.rolling(FAST_WINDOW).sum() / (sigma * math.sqrt(FAST_WINDOW))
        slow = returns.rolling(SLOW_WINDOW).sum() / (sigma * math.sqrt(SLOW_WINDOW))
        older = returns.shift(SLOW_WINDOW).rolling(REVERSAL_WINDOW).sum()
        reversal = -older / (sigma * math.sqrt(REVERSAL_WINDOW))

        fast_factor = 1.0 / (1.0 + PHI_FAST / TRADE_RATE)
        slow_factor = 1.0 / (1.0 + PHI_SLOW / TRADE_RATE)
        reversal_factor = 1.0 / (1.0 + PHI_REVERSAL / TRADE_RATE)
        score = (
            fast_factor * fast.clip(-SIGNAL_CLIP, SIGNAL_CLIP)
            + slow_factor * slow.clip(-SIGNAL_CLIP, SIGNAL_CLIP)
            + reversal_factor * reversal.clip(-SIGNAL_CLIP, SIGNAL_CLIP)
        ) / (fast_factor + slow_factor + reversal_factor)

        enough = returns.notna().cumsum() >= MIN_RETURNS
        count = enough.sum(axis=1)
        annual_vol = sigma * math.sqrt(DAYS_PER_YEAR)
        aim = (score * (TARGET_VOL / annual_vol)).div(count.where(count > 0), axis=0)
        return aim.where(enough, 0.0).fillna(0.0)
