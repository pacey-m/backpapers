"""12-month time-series momentum on futures, volatility-sized.

Paper: Levine, A. and Pedersen, L. H. (2016), "Which Trend Is Your Friend?",
Financial Analysts Journal 72(3), 51-66. doi:10.2469/faj.v72.n3.3

Rules (meta.json "rules"):
1. Trade 32 futures markets, the ones among the paper's instruments that our data
   covers: CL, BZ, RB, HO, NG, GC, SI, PL, HG, ZC, ZS, ZL, ZM, ZW, LE, HE, KT,
   CJ, TT, YO, ZT, ZF, ZN, ZB, ES, 6E, 6J, 6B, 6A, 6C, 6S and 6N (all front
   contracts, '=F').
2. Recompute all positions on every session (daily rebalancing); each day's
   portfolio is held until the next day's replaces it.
3. For each market, the signal is the log of its futures return index today minus
   the log of the index 260 sessions earlier (about 12 months), which equals the
   sum of the last 260 daily values of log(1 + return). Positive means long,
   negative means short, exactly zero means no position.
4. For each market, estimate annualised volatility as an exponentially weighted
   standard deviation of its daily returns with a centre of mass of 60 days
   (decay 60/61), using all returns available in the window up to and including
   today, annualised with the square root of 260 (our choice of annualisation
   factor).
5. The weight of each market, as notional exposure in fractions of NAV, is
   sign(signal) x 0.0065 / volatility, so every position targets 0.65%
   annualised volatility.
6. The portfolio is the plain sum of these positions, with no averaging over the
   number of markets and no portfolio-level volatility scaling. A market without
   260 sessions of returns has weight 0 (our choice). If the absolute weights add
   to more than 2, scale all weights proportionally so that they add to 2 (engine
   limit).

Implementation notes
* Returns are daily simple returns of the back-adjusted series.
* "260 sessions of returns" means that all of the last 260 daily returns are
  present (261 closes). A market with a missing one has weight 0.
* A zero or undefined volatility also gives weight 0.
* lookback = 500 sessions: the volatility estimate uses every return in this
  window (older returns would carry negligible weight).
* A full set of target weights is returned on every session.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_SESSIONS = 260
VOL_COM = 60
ANNUALISATION = 260
RISK_PER_MARKET = 0.0065
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "RB=F", "HO=F", "NG=F",
        "GC=F", "SI=F", "PL=F", "HG=F",
        "ZC=F", "ZS=F", "ZL=F", "ZM=F", "ZW=F",
        "LE=F", "HE=F",
        "KT=F", "CJ=F", "TT=F", "YO=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "ES=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6N=F",
    ]
    rebalance = "D"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[self.universe].pct_change()

        recent = np.log1p(returns.iloc[-SIGNAL_SESSIONS:])
        complete = recent.count() == SIGNAL_SESSIONS
        signal = recent.sum()

        ewm = returns.ewm(com=VOL_COM, min_periods=VOL_COM)
        vol = ewm.std().iloc[-1] * math.sqrt(ANNUALISATION)

        weights = {t: 0.0 for t in self.universe}
        for t in self.universe:
            sigma = float(vol[t])
            if not complete[t] or not math.isfinite(sigma) or sigma <= 0.0:
                continue
            direction = float(np.sign(signal[t]))
            weights[t] = direction * RISK_PER_MARKET / sigma

        gross = sum(abs(w) for w in weights.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            weights = {t: w * scale for t, w in weights.items()}
        return weights
