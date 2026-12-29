"""Daily growth-value rotation with a cost-based no-trade band (Russell 1000).

Paper: Salotra, G. and Pinsky, E. (2026), "Inertia or Reversal? Cost-Aware
Optimization of Growth-Value Rotation with Exchange-Traded Funds", Risks 14,
262. doi:10.3390/risks14110262

Rules (meta.json "rules"):
1. Daily signal: after each session's close, compute the spread x = (IWD
   adjusted close-to-close return) minus (IWF adjusted close-to-close return)
   for that session. Positive x means value beat growth.
2. Parameters are refreshed once a month and then held fixed. Use all daily
   spreads available up to the last session of the previous calendar month (our
   choice of window: the engine's history, at most about 700 sessions; require
   at least 250 spreads). rho is the OLS slope, with intercept, of x(k) on
   x(k-1). sigma is the sample standard deviation of x (our choice: ddof=1). If
   |rho| >= 1 or sigma is zero, make no change.
3. Set z = x / sigma for the latest session (the mean is not subtracted) and
   kappa = c / sigma, with a one-way cost c = 0.0002 (2 bps).
4. Solve for the function D(z) on 401 equally spaced points from -5 to 5:
   iterate D(z) = clip(rho*z + E[D(z') | z], -2*kappa, 2*kappa), starting from
   zero, until the largest absolute change is below 1e-11. Here z' is normal
   with mean rho*z and variance 1 - rho^2, discretised into cells centred on the
   grid points with both tails added to the end cells. Then
   H(z) = rho*z + E[D(z') | z], keeping the sign of rho.
5. Decision: if H(z) > 2*kappa, the desired style is value (IWD). If
   H(z) < -2*kappa, the desired style is growth (IWF). Otherwise keep the
   existing position. A negative rho therefore gives reversal and a positive rho
   gives inertia.
6. Positions: the portfolio is fully invested and long only. A desired style
   gets 100% of NAV and the other ETF 0%. Trade only when the desired style
   differs from the position held; otherwise return no change.
7. Start: at the first decision, hold 50% IWF and 50% IWD, unless the band is
   already crossed, in which case hold 100% of the desired style. Keep the 50/50
   position, letting the weights drift, until the band is first crossed.
8. Timing: decide at the close of every session using the completed
   close-to-close spread. Orders fill at the next session's open.

Implementation notes
* One bar per day ("1Day") and a single "close" decision, so orders fill at the
  next session's open.
* The fit uses the last 676 spreads ending in the previous calendar month. A
  700-row window always holds at least that many (a month has at most 23
  sessions), so rho and sigma stay exactly fixed within each month.
* No state is kept between calls: D is solved again at every decision, which
  gives the same result as caching it per month.
* H is evaluated at the actual z (also when |z| > 5), using the same cells.
* The position is inferred from ctx.holdings: nothing held is the first
  decision, both ETFs held is the initial 50/50 mix, one ETF held is the
  current style.
* If the parameters cannot be estimated, nothing is traded (also at the first
  decision).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VALUE = "IWD"
GROWTH = "IWF"
COST = 0.0002
FIT_SPREADS = 676
MIN_SPREADS = 250
TOLERANCE = 1e-11
MAX_ITERATIONS = 100_000
GRID = np.linspace(-5.0, 5.0, 401)
EDGES = np.concatenate(([-np.inf], (GRID[:-1] + GRID[1:]) / 2.0, [np.inf]))
ERF = np.vectorize(math.erf, otypes=[float])


def cell_probabilities(means: np.ndarray, sd: float) -> np.ndarray:
    """P(z' falls in each grid cell), one row per conditional mean."""
    cdf = 0.5 * (1.0 + ERF((EDGES[None, :] - means[:, None]) / (sd * math.sqrt(2.0))))
    return np.diff(cdf, axis=1)


def band_value(z: float, rho: float, kappa: float) -> float:
    """H(z) = rho*z + E[D(z') | z], with D solved by fixed-point iteration."""
    sd = math.sqrt(1.0 - rho * rho)
    bound = 2.0 * kappa
    transition = cell_probabilities(rho * GRID, sd)
    d = np.zeros(len(GRID))
    for _ in range(MAX_ITERATIONS):
        updated = np.clip(rho * GRID + transition @ d, -bound, bound)
        change = float(np.max(np.abs(updated - d)))
        d = updated
        if change < TOLERANCE:
            break
    at_z = cell_probabilities(np.array([rho * z]), sd)[0]
    return rho * z + float(at_z @ d)


class Strategy(BaseStrategy):
    universe = ["IWF", "IWD"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        returns = prices[[VALUE, GROWTH]].pct_change(fill_method=None)
        spread = (returns[VALUE] - returns[GROWTH]).dropna()
        if spread.empty or spread.index[-1] != prices.index[-1]:
            return None

        latest = prices.index[-1]
        month = spread.index.year * 12 + spread.index.month
        history = spread[month < latest.year * 12 + latest.month].iloc[-FIT_SPREADS:]
        if len(history) < MIN_SPREADS:
            return None

        x = history.to_numpy(dtype=float)
        lag = x[:-1] - x[:-1].mean()
        lead = x[1:] - x[1:].mean()
        lag_ss = float(lag @ lag)
        sigma = float(np.std(x, ddof=1))
        if not (sigma > 0.0 and lag_ss > 0.0):
            return None
        rho = float(lag @ lead) / lag_ss
        if not abs(rho) < 1.0:
            return None

        z = float(spread.iloc[-1]) / sigma
        kappa = COST / sigma
        h = band_value(z, rho, kappa)
        desired = None
        if h > 2.0 * kappa:
            desired = VALUE
        elif h < -2.0 * kappa:
            desired = GROWTH

        held = [t for t in self.universe if ctx.holdings.get(t, 0.0) != 0.0]
        if desired is None:
            if not held:
                return {GROWTH: 0.5, VALUE: 0.5}
            return None
        if held == [desired]:
            return None
        return {t: (1.0 if t == desired else 0.0) for t in self.universe}
