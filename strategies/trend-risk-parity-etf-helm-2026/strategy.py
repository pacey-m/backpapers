"""Trend-following risk-parity ETF portfolio (Pre-Registered Bet A).

Paper: Helm, C. (2026), "Three Pre-Registered Bets: A One-Shot Out-of-Sample
Test of Retail Strategy Candidates", Figshare. doi:10.6084/m9.figshare.34781529

Rules (meta.json "rules"):
1. Universe: SPY, EFA, EEM, IEF, TLT, GLD, DBC, VNQ.
2. On the last session of each month, compute for each ETF its 200-session
   simple moving average of daily adjusted closes, including the current close.
3. An ETF is 'in trend' if its current close is strictly above its 200-session
   moving average.
4. For each ETF, compute the annualised volatility as the standard deviation of
   its last 60 daily simple returns times sqrt(252).
5. Raw risk-parity weights: inverse volatility, 1/vol_i, for all eight ETFs,
   normalised so that the eight weights sum to 1.
6. Final weight = raw weight if the ETF is in trend, otherwise 0. Do not
   renormalise: the weight of out-of-trend ETFs stays in cash, which earns
   nothing.
7. Long-only, no leverage: total weight is at most 1. Weights are held until
   the next month-end rebalance.

Implementation notes
* If the window holds fewer than 200 closes or 61 closes (60 returns), or any
  of the required values is missing, every ETF gets weight 0 (all cash).
* Volatility uses the sample standard deviation (pandas default, ddof=1); the
  choice does not affect the normalised weights.
* An ETF whose volatility is zero or NaN gets weight 0 and is left out of the
  inverse-volatility normalisation (it cannot have a finite 1/vol). This never
  happens with the real data.
* The inverse-volatility weights are normalised across all eight ETFs before
  the trend filter, so the invested total is below 1 when some are out of trend.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
* lookback = 260 sessions comfortably covers the 200-session average.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 200
VOL_WINDOW = 60
ANNUALISE = math.sqrt(252.0)


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "IEF", "TLT", "GLD", "DBC", "VNQ"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < max(SMA_WINDOW, VOL_WINDOW + 1):
            return flat

        close = prices.iloc[-1]
        sma = prices.iloc[-SMA_WINDOW:].mean(skipna=False)
        rets = prices.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
        vol = rets.std(skipna=False) * ANNUALISE

        inv_vol = {}
        for t in self.universe:
            v = float(vol[t])
            inv_vol[t] = 1.0 / v if np.isfinite(v) and v > 0.0 else 0.0
        total = sum(inv_vol.values())
        if total <= 0.0:
            return flat

        out = {}
        for t in self.universe:
            c, m = float(close[t]), float(sma[t])
            in_trend = np.isfinite(c) and np.isfinite(m) and c > m
            out[t] = float(inv_vol[t] / total) if in_trend else 0.0
        return out
