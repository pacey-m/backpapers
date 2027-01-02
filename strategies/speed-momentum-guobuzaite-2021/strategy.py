"""Slow-minus-fast time-series momentum across futures markets.

Paper: Guobužaitė, R. and Teresienė, D. (2021), "Can Economic Factors Improve
Momentum Trading Strategies? The Case of Managed Futures during the COVID-19
Pandemic", Economies 9(2), 86. doi:10.3390/economies9020086

Rules (meta.json "rules"):
1. Trade the 36 listed futures. Decide every session using data up to and
   including that day's close; the new weights are traded at the next session's
   close.
2. For each market and each lookback of t sessions, take the sign (+1, -1 or 0)
   of the return from the close t sessions ago to the decision day's close. The
   long-term signal is the simple average of these signs for all t from 189 to
   252 (9 to 12 months); the short-term signal is their average for all t from
   21 to 63 (1 to 3 months). A month is counted as 21 sessions (our choice).
3. Each market's combined signal is the long-term signal minus the short-term
   signal, a number between -2 and +2: the long-term momentum position is bought
   and the short-term one is sold.
4. Estimate each market's daily volatility from its last 60 daily returns:
   variance = (1 - 0.4) times the sum over k = 0..59 of 0.4^k times
   (r(D-k) - rbar)^2, where r(D) is the decision day's return and rbar is the
   simple average of the 60 returns (our choice). Volatility is the square root.
5. Each market's weight is (1/L) x combined signal x 0.4 / (sqrt(261) x daily
   volatility), where L is the number of markets with enough history on that day
   (253 closes) (our choice); a market with zero or missing volatility gets zero
   weight.
6. If the sum of absolute weights exceeds 2, multiply all weights by the same
   factor so that it equals 2 (our choice, forced by the engine's limit).
   Otherwise keep the weights as they are.

Implementation notes
* Each market's signals and volatility use its own non-missing closes up to the
  decision date. Returns are price ratios on the back-adjusted series.
* Both lookback ranges are inclusive. k = 0 is the decision day's return.
* A market with fewer than 253 closes gets zero weight and is not counted in L.
  A market with zero or missing volatility gets zero weight but stays in L.
* The one-session execution lag is the engine's; no extra lag is added.
* The gross cap scales to a hair under 2 so that rounding cannot breach it.
* lookback = 260 sessions covers the 253 closes, with a little room for a
  missing price.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LOOKBACKS = np.arange(189, 253)
SHORT_LOOKBACKS = np.arange(21, 64)
HISTORY = 253
VOL_WINDOW = 60
DECAY = 0.4
DECAY_WEIGHTS = (1.0 - DECAY) * DECAY ** np.arange(VOL_WINDOW)
TARGET_VOL = 0.4
ANNUAL_DAYS = 261
MAX_GROSS = 2.0
CAPPED_GROSS = 1.999999


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "6A=F", "6B=F", "6C=F", "6E=F", "6J=F", "6M=F", "6N=F",
        "ZL=F", "CJ=F", "CL=F", "ZC=F", "TT=F", "GF=F", "GC=F", "HG=F", "HO=F", "KT=F", "LE=F", "HE=F",
        "NG=F", "PA=F", "PL=F", "YO=F", "ZM=F", "SI=F", "ZS=F", "ZW=F", "RB=F",
    ]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        result = {ticker: 0.0 for ticker in self.universe}
        unscaled: dict[str, float] = {}
        markets = 0

        for ticker in self.universe:
            values = prices[ticker].to_numpy(dtype=float)
            close = values[~np.isnan(values)]
            if close.size < HISTORY:
                continue
            markets += 1

            today = close[-1]
            slow = np.sign(today / close[-1 - LONG_LOOKBACKS] - 1.0).mean()
            fast = np.sign(today / close[-1 - SHORT_LOOKBACKS] - 1.0).mean()
            signal = float(slow - fast)

            returns = close[-VOL_WINDOW:] / close[-VOL_WINDOW - 1:-1] - 1.0
            deviations = returns[::-1] - returns.mean()
            vol = math.sqrt(float(np.sum(DECAY_WEIGHTS * deviations ** 2)))

            if not math.isfinite(signal) or not math.isfinite(vol) or vol <= 0.0:
                continue
            unscaled[ticker] = signal * TARGET_VOL / (math.sqrt(ANNUAL_DAYS) * vol)

        for ticker, value in unscaled.items():
            result[ticker] = float(value / markets)

        gross = sum(abs(weight) for weight in result.values())
        if gross > MAX_GROSS:
            scale = CAPPED_GROSS / gross
            result = {ticker: weight * scale for ticker, weight in result.items()}
        return result
