"""Volatility-scaled time-series momentum in bitcoin and ether.

Paper: Jenefer, B. M. and Pranav Kumar, M. (2026), "Time-Series Momentum in
Cryptocurrency Markets: A Pre and Post Spot Bitcoin ETF Analysis", Journal
Publication of International Research for Engineering and Management (JOIREM)
04(4). doi:10.5281/zenodo.19671501

Rules (meta.json "rules"):
1. Trade BTC-USD and ETH-USD. The portfolio is an equal-weighted average over the
   assets available, so at month-end decisions before January 2024 bitcoin and
   ether each have a slice of one half.
2. From the month-end decision of 31 January 2024 onward, two spot bitcoin ETFs
   (IBIT and FBTC) are also in the paper's portfolio, and BTC-USD carries their
   equal slices: bitcoin's slice becomes three quarters and ether's one quarter
   (the switch date and the use of bitcoin's own history for the ETF slices are
   our choice).
3. At each month-end (the last UTC calendar day of the month), compute each coin's
   cumulative return over the past 252 daily sessions: close today divided by the
   close 252 sessions earlier, minus 1. The signal is +1 (long) if this return is
   positive, otherwise -1 (short).
4. For each coin, compute realised volatility as the standard deviation of its
   last 60 daily simple returns times the square root of 252 (annualisation factor
   is our choice). The position size is 40% divided by this volatility, capped at
   2.0. The coin's target weight is its slice times the signal times the position
   size, so gross exposure never exceeds 2.
5. Set both the signal and the position size only at month-end (monthly sizing is
   our choice), and hold the target weights through the following calendar month
   until the next month-end.

Implementation notes
* Crypto calendar: one row per UTC day, so the 252 and 60 windows are calendar days.
* The standard deviation is the sample one (ddof=1).
* A return of exactly zero gives a short signal.
* A coin with fewer than 253 closes (or 61 for the volatility), or with a zero or
  undefined volatility, gets weight 0. The other coin's slice is not changed.
* The engine's one forced initial decision need not be a month-end; the latest
  close then stands in for the month-end close.
* lookback = 253 closes gives the 252-session return.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_DAYS = 252
VOL_DAYS = 60
ANNUALISATION = 252
TARGET_VOL = 0.40
MAX_SIZE = 2.0
ETF_SWITCH = pd.Timestamp("2024-01-31")
SLICES_BEFORE = {"BTC-USD": 0.50, "ETH-USD": 0.50}
SLICES_AFTER = {"BTC-USD": 0.75, "ETH-USD": 0.25}


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "M"
    lookback = MOMENTUM_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        slices = SLICES_AFTER if ctx.date >= ETF_SWITCH else SLICES_BEFORE
        target: dict[str, float] = {}
        for coin in self.universe:
            target[coin] = 0.0
            close = prices[coin].dropna()
            if len(close) < max(MOMENTUM_DAYS, VOL_DAYS) + 1:
                continue
            momentum = float(close.iloc[-1] / close.iloc[-(MOMENTUM_DAYS + 1)]) - 1.0
            returns = close.iloc[-(VOL_DAYS + 1):].pct_change().iloc[1:]
            vol = float(returns.std(ddof=1)) * math.sqrt(ANNUALISATION)
            if not math.isfinite(momentum) or not math.isfinite(vol) or vol <= 0.0:
                continue
            signal = 1.0 if momentum > 0.0 else -1.0
            size = min(TARGET_VOL / vol, MAX_SIZE)
            target[coin] = slices[coin] * signal * size
        return target
