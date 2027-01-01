"""Volatility targeting with a tapered return window.

Paper: Patel, Z. (2026), "When a shock leaves the window: Trading less at the
same signal age", Zenodo. doi:10.5281/zenodo.25791664

Rules (meta.json "rules"):
1. Each day compute x, the daily excess return of the US equity market: VTI's
   close-to-close return minus BIL's return over the same session.
2. Build fixed weights by return age i (0 = the latest session). Let
   a = 34269/6510868, b = -119/930124 and c = 869/17887. For each integer k from
   1 upwards, d(k) = max(0, a*k + b*k^2 - c), which is positive only for k = 14
   to 27. The weight w(i) is the sum of d(k) over all k > i. So ages 0 to 13 each
   get c (about 4.858%), the weights then decline over ages 14 to 26, and ages 27
   and older get zero. The weights sum to 1.
3. The annualised variance estimate is V = 252 times the sum over i = 0 to 26 of
   w(i) times x(i) squared, with no subtraction of the mean.
4. The VTI weight is min(1, 0.10 / sqrt(V)), and 1 if V is zero. The rest of the
   portfolio (1 minus the VTI weight) is held in BIL. There is no leverage and no
   short position. The position is rarely or never fully out of equities; it only
   shrinks when estimated volatility exceeds 10%.
5. Rebalance every session to the target, with no trading band. The signal uses
   returns up to and including day t, and the trade is executed at the close of
   day t+1.

Implementation notes
* The 27 returns of ages 0 to 26 need 28 closes of both VTI and BIL. If fewer are
  available or any are missing, both weights are 0 (no position, all in cash).
* d(k) is evaluated for k = 1 to 40, which covers every positive term. The
  weights are used as the formula gives them, without renormalising.
* The one-session execution delay is applied by the engine.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

A = 34269 / 6510868
B = -119 / 930124
C = 869 / 17887
MAX_K = 40
AGES = 27                # return ages 0..26 carry weight
CLOSES = AGES + 1
TARGET_VOL = 0.10
ANNUALISATION = 252.0
MAX_WEIGHT = 1.0

_K = np.arange(1, MAX_K + 1, dtype=float)
_D = np.maximum(0.0, A * _K + B * _K ** 2 - C)
# _D[i:] holds d(k) for every k > i.
AGE_WEIGHTS = np.array([_D[i:].sum() for i in range(AGES)])


class Strategy(BaseStrategy):
    universe = ["VTI", "BIL"]
    rebalance = "D"
    lookback = CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices[["VTI", "BIL"]].iloc[-CLOSES:]
        if len(window) < CLOSES or bool(window.isna().any().any()):
            return {"VTI": 0.0, "BIL": 0.0}

        returns = window.pct_change().iloc[1:]
        excess = (returns["VTI"] - returns["BIL"]).to_numpy()[::-1]  # index = age
        variance = ANNUALISATION * float(np.sum(AGE_WEIGHTS * excess ** 2))

        if variance > 0.0:
            equity = min(MAX_WEIGHT, TARGET_VOL / math.sqrt(variance))
        else:
            equity = MAX_WEIGHT
        return {"VTI": float(equity), "BIL": float(1.0 - equity)}
