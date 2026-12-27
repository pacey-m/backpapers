"""Volatility-conditioned reversion in commodity futures spreads.

Paper: Binkert, B., Itkin, D., Mangers Bastian, P. and Teichmann, J. (2026),
"Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity",
Mathematical Finance. doi:10.1111/mafi.70072

Rules (meta.json "rules"):
1. The four pairs, written as (first leg, second leg), are (CL=F, BZ=F),
   (ZC=F, ZW=F), (ZS=F, ZM=F) and (LE=F, HE=F). ES=F is used only for the
   volatility factor and always has weight 0.
2. Decide at every daily close. Orders are filled by the engine at the next
   session's close.
3. Factor: on each session t, y_t is the natural log of the annualised standard
   deviation (sample standard deviation times the square root of 252) of the
   last 21 daily simple returns of ES=F up to and including t.
4. Spread: for each pair, take the last 252 sessions up to and including the
   decision date. Each leg's cumulative log-return series is the running sum of
   log(1 + daily simple return) of its back-adjusted futures price. The spread
   S_t is the first leg's series minus the second leg's (hedge ratio fixed at 1).
5. Conditional mean: over those 252 sessions, fit by ordinary least squares
   S_t = a + b * y_t, separately for each pair. The fit is redone at every
   decision.
6. Signal: z is the residual on the decision date divided by the sample standard
   deviation of the 252 residuals.
7. Position: g = -z / 2, clipped to the range -1 to +1. The pair's first leg gets
   weight 0.25 * g and its second leg gets weight -0.25 * g. A positive g is
   long the first leg and short the second.
8. Positions are reset to these targets every day. Gross exposure is at most 2
   (four pairs, two legs each, at most 0.25 per leg). A pair without enough
   data, or with a zero residual standard deviation, has weight 0.

Implementation notes
* Missing closes are forward-filled, so a missing day has a zero return. A day's
  return is also 0 if the price or the previous price is zero or negative, or if
  the return is -100% or below.
* "Enough data" means a price (after forward-filling) for every session needed:
  253 prices for each leg (252 returns) and 273 for ES=F (252 factor values,
  each from 21 returns). Without it for ES=F, or if the factor is undefined
  (zero volatility) or has no variance in the window, every weight is 0.
* A residual standard deviation below a tiny tolerance counts as zero, to absorb
  floating-point rounding.
* The full set of target weights is returned at every decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [("CL=F", "BZ=F"), ("ZC=F", "ZW=F"), ("ZS=F", "ZM=F"), ("LE=F", "HE=F")]
FACTOR_TICKER = "ES=F"
VOL_WINDOW = 21
FIT_WINDOW = 252
ANNUALISATION = 252
Z_SCALE = 2.0
LEG_WEIGHT = 0.25
MIN_STD = 1e-12

LEG_PRICES = FIT_WINDOW + 1
FACTOR_PRICES = FIT_WINDOW + VOL_WINDOW


class Strategy(BaseStrategy):
    universe = ["CL=F", "BZ=F", "ZC=F", "ZW=F", "ZS=F", "ZM=F", "LE=F", "HE=F", "ES=F"]
    rebalance = "D"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        filled = prices.ffill()
        if not _has_history(filled[FACTOR_TICKER], FACTOR_PRICES):
            return target

        previous = filled.shift(1)
        returns = filled / previous - 1.0
        valid = (filled > 0.0) & (previous > 0.0) & (returns > -1.0)
        returns = returns.where(valid, 0.0)

        vol = returns[FACTOR_TICKER].rolling(VOL_WINDOW).std() * math.sqrt(ANNUALISATION)
        vol_window = vol.iloc[-FIT_WINDOW:].to_numpy(dtype=float)
        if not bool(np.all(np.isfinite(vol_window) & (vol_window > 0.0))):
            return target
        factor = np.log(vol_window)
        if float(factor.max() - factor.min()) <= MIN_STD:
            return target
        factor_dev = factor - factor.mean()
        factor_ss = float(np.dot(factor_dev, factor_dev))

        log_returns = np.log1p(returns.iloc[-FIT_WINDOW:])
        for first, second in PAIRS:
            if not (_has_history(filled[first], LEG_PRICES)
                    and _has_history(filled[second], LEG_PRICES)):
                continue
            spread = (log_returns[first].cumsum() - log_returns[second].cumsum()).to_numpy(dtype=float)
            spread_dev = spread - spread.mean()
            slope = float(np.dot(factor_dev, spread_dev)) / factor_ss
            residuals = spread_dev - slope * factor_dev
            residual_std = float(residuals.std(ddof=1))
            if not math.isfinite(residual_std) or residual_std <= MIN_STD:
                continue
            z = float(residuals[-1]) / residual_std
            position = max(-1.0, min(1.0, -z / Z_SCALE))
            target[first] = LEG_WEIGHT * position
            target[second] = -LEG_WEIGHT * position
        return target


def _has_history(series: pd.Series, rows: int) -> bool:
    """True if the forward-filled series has a price on each of the last ``rows`` sessions."""
    return len(series) >= rows and bool(series.iloc[-rows:].notna().all())
