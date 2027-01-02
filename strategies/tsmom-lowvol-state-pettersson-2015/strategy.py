"""Time-series momentum in low-volatility states (index futures).

Paper: Pettersson, J. (2015), "Essays on Momentum and Risk", Publications of the
Hanken School of Economics, No. 289 (doctoral thesis, Essay 2).
http://hdl.handle.net/10138/155628

Rules (meta.json "rules"):
1. Markets: ES=F, NQ=F and YM=F. Decide at the close of every session, using each
   future's daily simple returns (back-adjusted series). All steps below are done
   separately for each market.
2. Volatility: the annualised ex-ante volatility on a day is the square root of
   261 times the exponentially weighted variance of daily returns up to and
   including that day. The weights have a centre of mass of 60 days (decay
   60/61), and the variance is taken around the exponentially weighted mean with
   the same weights. At least 60 returns are required before an estimate is used
   (our choice).
3. Volatility state: a market is in the low state on a day if that day's
   volatility is strictly below the simple average of the last 120 daily
   volatility estimates, the current one included (our choice). Otherwise it is
   not in the low state.
4. Signal: the sign of the market's return over the past 24 sessions (close today
   divided by close 24 sessions earlier, minus 1). Positive means long, negative
   means short, and exactly zero means no position (our choice). No session is
   skipped between the evaluation period and the start of the holding period. The
   paper takes the sign of the return in excess of the one-month US T-bill rate;
   that rate cannot be read in a futures-only universe, so the futures return is
   used with nothing subtracted (a change forced by the data).
5. Size of a new position: the sign times 10% divided by the market's current
   annualised volatility, times 1/N, where N = 3 is the fixed number of markets
   (our choice of N, because we have three markets). The paper uses 40% instead
   of 10%; the whole portfolio is scaled down by this one constant to stay within
   the engine's exposure limit, which keeps the relative sizes across days and
   markets unchanged. The share of a market with no position is not
   redistributed to the others.
6. Entry filter: a new position is opened on a day only if the market is in the
   low-volatility state that day; otherwise that day's new position is zero.
   Positions opened earlier are kept, with their original direction and size,
   even if the state later changes.
7. Holding period and overlap: each day's positions are held for 24 sessions. The
   target weight of a market is the equally weighted average of the positions
   opened on the last 24 decision days (today and the 23 before), with days that
   opened nothing counting as zero.
8. Safeguard required by the engine: if the sum of absolute target weights ever
   exceeds 2, scale all weights down proportionally to a sum of 2. At the 10%
   scale this is expected to happen rarely if at all. Any capital not used is
   left idle.

Implementation notes
* expanding = True: the exponentially weighted variance uses every return since
  the history begins. Everything is recomputed from prices on each call, so no
  state is kept. Each of the last 24 positions is sized with the volatility of
  the day it was opened, not today's.
* Each market is computed on its own non-missing prices.
* A market has zero weight until all of its last 24 days have a defined 120-day
  volatility average. lookback = 203 sessions is the least that allows this
  (60 returns, then 120 estimates, then 24 days).
* The target is sent every session, so holdings that drifted are reset to it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ANNUAL_DAYS = 261
EWMA_COM = 60
MIN_RETURNS = 60
STATE_WINDOW = 120
SIGNAL_DAYS = 24
HOLD_DAYS = 24
TARGET_VOL = 0.10
N_MARKETS = 3
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "YM=F"]
    rebalance = "D"
    lookback = MIN_RETURNS + STATE_WINDOW + HOLD_DAYS - 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: self._target(prices[ticker].dropna()) for ticker in self.universe}
        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            target = {ticker: w * MAX_GROSS / gross for ticker, w in target.items()}
        return target

    def _target(self, close: pd.Series) -> float:
        """Average of the positions opened on the last HOLD_DAYS sessions."""
        returns = close.pct_change()
        variance = returns.ewm(com=EWMA_COM, min_periods=MIN_RETURNS).var(bias=True)
        vol = np.sqrt(ANNUAL_DAYS * variance)
        average = vol.rolling(STATE_WINDOW).mean()
        recent = average.iloc[-HOLD_DAYS:]
        if len(recent) < HOLD_DAYS or recent.isna().any():
            return 0.0

        sign = np.sign(close / close.shift(SIGNAL_DAYS) - 1.0)
        opens = (vol < average) & (vol > 0.0)
        new = (sign * TARGET_VOL / vol / N_MARKETS).where(opens, 0.0)
        return float(new.iloc[-HOLD_DAYS:].fillna(0.0).mean())
