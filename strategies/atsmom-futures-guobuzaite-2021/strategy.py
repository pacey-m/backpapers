"""Adaptive time-series momentum across futures markets (ATSMOM).

Paper: Guobužaitė, R. and Teresienė, D. (2021), "Can Economic Factors Improve
Momentum Trading Strategies? The Case of Managed Futures during the COVID-19
Pandemic", Economies 9(2), 86. doi:10.3390/economies9020086

Rules (meta.json "rules"):
1. Trade daily. The portfolio has 38 equal slots: one for each of the 36 futures,
   plus a second slot for CL=F (standing for the paper's E-mini crude oil) and
   for 6E=F (standing for its E-mini EUR/USD), so L = 38.
2. On each decision date d, use closes up to and including d only. The engine
   trades at the next close, which gives the paper's two-day lag between the
   last price used and the end of the first return earned.
3. For each market and for every whole number t from 10 to 260 (251 lookbacks),
   take the sign (+1, -1, or 0 if unchanged) of the return from the close t-1
   sessions before d to the close on d.
4. The market's signal is the sum of these 251 signs divided by 251, a number
   between -1 and +1. No second sign function is applied to this average.
5. Daily volatility of each market: take the last 60 daily returns up to d, with
   k = 0 for the most recent and k = 59 for the oldest. The variance is
   (1 - 0.4) times the sum of 0.4^k times (return_k - mean)^2, where 0.4 is the
   decay factor and mean is the simple average of the 60 returns (our choice).
   The volatility is its square root.
6. The position for one slot is the signal times (0.4 / sqrt(261)) divided by the
   daily volatility, which targets 40% annualised volatility per market.
7. The weight of each future is the sum of its slot positions divided by L = 38
   (CL=F and 6E=F count twice). Positive weights are long and negative weights
   are short.
8. If the sum of absolute weights exceeds 2, multiply all weights by 2 divided by
   that sum (our choice, forced by the engine's exposure limit). Otherwise leave
   them unscaled.

Implementation notes
* Returns and lookback signs are computed from the back-adjusted series (ratios of
  closes only, never price levels).
* A market needs 260 closes (t = 260 compares the close on d with the close 259
  sessions earlier). A market with any missing close in that window, or with a
  volatility that is zero or not finite, gets weight 0; L stays 38.
* The EWMA weights 0.6 * 0.4^k are not renormalised (they sum to essentially 1).
* No volatility floor and no per-market cap. The gross limit is applied after the
  duplicate slots are combined. Every session is rebalanced to the new targets.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_T = 10
MAX_T = 260
N_LOOKBACKS = MAX_T - MIN_T + 1
VOL_WINDOW = 60
DECAY = 0.4
TARGET_VOL = 0.40
DAYS_PER_YEAR = 261
DOUBLE_SLOT = ("CL=F", "6E=F")
N_SLOTS = 38
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "6A=F", "6B=F", "6C=F", "6E=F", "6J=F", "6M=F", "6N=F",
        "ZL=F", "CJ=F", "CL=F", "ZC=F", "TT=F", "GF=F", "GC=F",
        "HG=F", "HO=F", "KT=F", "LE=F", "HE=F", "NG=F", "PA=F",
        "PL=F", "YO=F", "ZM=F", "SI=F", "ZS=F", "ZW=F", "RB=F",
    ]
    rebalance = "D"
    lookback = MAX_T

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MAX_T:
            return {ticker: 0.0 for ticker in self.universe}

        closes = prices[self.universe].to_numpy(dtype=float)[-MAX_T:]
        complete = np.isfinite(closes).all(axis=0)

        # Closes t-1 sessions before d, for t = 260 down to 10 (the first 251 rows).
        past = closes[:N_LOOKBACKS]
        signal = np.sign(closes[-1] / past - 1.0).sum(axis=0) / N_LOOKBACKS

        recent = closes[-(VOL_WINDOW + 1):]
        returns = (recent[1:] / recent[:-1] - 1.0)[::-1]  # row k = k sessions before d
        decay = DECAY ** np.arange(VOL_WINDOW)
        deviations = returns - returns.mean(axis=0)
        variance = (1.0 - DECAY) * (decay[:, None] * deviations ** 2).sum(axis=0)
        vol = np.sqrt(variance)

        usable = complete & np.isfinite(vol) & (vol > 0.0)
        daily_target = TARGET_VOL / math.sqrt(DAYS_PER_YEAR)
        position = np.zeros(len(self.universe))
        position[usable] = signal[usable] * daily_target / vol[usable]

        slots = np.array([2.0 if ticker in DOUBLE_SLOT else 1.0 for ticker in self.universe])
        weight = position * slots / N_SLOTS

        gross = float(np.abs(weight).sum())
        if gross > MAX_GROSS:
            weight = weight * (MAX_GROSS / gross)

        return {ticker: float(w) for ticker, w in zip(self.universe, weight)}
