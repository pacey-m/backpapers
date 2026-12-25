"""Total portfolio macro factor risk balancing.

Paper: Bass, R., Gladstone, S. and Ang, A. (2017), "Total Portfolio Factor, Not
Just Asset, Allocation", The Journal of Portfolio Management 43(5).
doi:10.3905/jpm.2017.43.5.038

Rules (meta.json "rules"):
1. Decide at the last session of each month, using daily simple returns of
   adjusted closes over the latest 252 sessions (253 prices).
2. Build six daily factor return series: growth = ACWI; real rates = TIP;
   inflation = TIP minus IEF; credit = LQD minus IEF; emerging markets = EEM
   minus ACWI; liquidity = IWM minus SPY.
3. For each factor, compute the sample standard deviation of its daily returns
   over the 252-session window.
4. Give each factor an exposure proportional to the inverse of that standard
   deviation, normalised so the six exposures sum to 1 (balanced stand-alone
   risk, always long each factor).
5. Turn factor exposures into ETF weights by adding up the legs: each factor adds
   its exposure to its long ETF and, for spreads, subtracts the same exposure
   from its short ETF. Weights in the same ETF are netted.
6. Estimate the annualised volatility of the netted ETF portfolio from the sample
   covariance matrix of the seven ETFs' daily returns over the same window
   (times 252).
7. Multiply all weights by 8% divided by that estimated volatility. If the sum of
   absolute weights would then exceed 2, scale all weights down so it equals 2.
8. Capital not used stays in cash. Hold the weights until the next month-end.

Implementation notes
* The window is the last 253 rows on which all seven ETFs have a price. With
  fewer such rows, or if a factor or portfolio volatility is zero or not finite,
  every weight is zero.
* Standard deviations and the covariance matrix use ddof=1.
* ETF weights are netted before the portfolio volatility and gross exposure are
  computed. Short positions from the spread legs are intended.
* The engine's one forced initial decision, before reporting starts, is not a
  month-end; the same calculation uses the latest 253 prices there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
ANNUALISATION = 252
TARGET_VOL = 0.08
MAX_GROSS = 2.0

# factor: (long ETF, short ETF or None)
FACTORS: dict[str, tuple[str, str | None]] = {
    "growth": ("ACWI", None),
    "real_rates": ("TIP", None),
    "inflation": ("TIP", "IEF"),
    "credit": ("LQD", "IEF"),
    "emerging_markets": ("EEM", "ACWI"),
    "liquidity": ("IWM", "SPY"),
}


class Strategy(BaseStrategy):
    universe = ["ACWI", "TIP", "IEF", "LQD", "EEM", "IWM", "SPY"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        window = prices[self.universe].dropna().iloc[-(WINDOW + 1):]
        if len(window) < WINDOW + 1:
            return flat
        returns = window.pct_change().iloc[1:]

        inverse_vol: dict[str, float] = {}
        for factor, (long_leg, short_leg) in FACTORS.items():
            series = returns[long_leg]
            if short_leg is not None:
                series = series - returns[short_leg]
            vol = float(series.std(ddof=1))
            if not math.isfinite(vol) or vol <= 0.0:
                return flat
            inverse_vol[factor] = 1.0 / vol
        total = sum(inverse_vol.values())

        net = dict(flat)
        for factor, (long_leg, short_leg) in FACTORS.items():
            exposure = inverse_vol[factor] / total
            net[long_leg] += exposure
            if short_leg is not None:
                net[short_leg] -= exposure

        vector = np.array([net[t] for t in self.universe])
        cov = returns.cov(ddof=1).to_numpy()
        variance = float(vector @ cov @ vector) * ANNUALISATION
        if not math.isfinite(variance) or variance <= 0.0:
            return flat

        scaled = vector * (TARGET_VOL / math.sqrt(variance))
        gross = float(np.abs(scaled).sum())
        if gross > MAX_GROSS:
            scaled = scaled * (MAX_GROSS / gross)

        return {t: float(w) for t, w in zip(self.universe, scaled)}
