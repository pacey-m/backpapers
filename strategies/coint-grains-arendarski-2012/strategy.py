"""Cointegration trade in corn, soybean and wheat futures.

Paper: Arendarski, P. and Postek, Ł. (2012), "Cointegration Based Trading Strategy
For Soft Commodities Market", University of Warsaw, Faculty of Economic Sciences
Working Papers No. 2/2012 (68). http://www.wne.uw.edu.pl/inf/wyd/WP/WNE_WP68.pdf

Rules (meta.json "rules"):
1. Use the CME corn (ZC=F), soybean (ZS=F) and wheat (ZW=F) futures. Take one
   observation per week, the close of the week's last session, and work with
   natural logarithms of these prices.
2. Estimate the long-run relationship once, on all weekly observations from the
   first one the data holds (futures history begins in 2012) through the last week
   of 2023, and keep it fixed afterwards. This is the longest window that still
   leaves three years of backtest (our choice of window). Use the Johansen method
   for a VAR with 4 lags (3 lagged differences), with a linear trend in the data,
   an intercept and a linear trend in the cointegrating equations, and exactly 2
   cointegrating vectors.
3. Normalise the two vectors so that one expresses log corn and the other log
   soybeans as a function of log wheat, an intercept and a linear trend (the trend
   keeps counting weeks after the estimation window). The intercept gives a zero
   average gap over the estimation window (our choice). Each week's gap for corn
   and for soybeans is the actual log price minus this fitted value.
4. Make the first decision on the last weekly close of 2023, so that positions
   start with 2024, and then decide on every fourth weekly close (the starting
   week is our choice). Set new weights from the current gaps and hedge ratios on
   those dates and make no change in between. Hold nothing before the first
   decision.
5. For corn and for soybeans separately, compute the minimum-variance hedge ratio h
   against wheat: correlation of the crop's and wheat's weekly returns times the
   crop's return standard deviation divided by wheat's, over the latest 20 weekly
   log returns (log returns are our choice).
6. Corn strategy: if the corn gap is positive, short corn with weight 1 and buy
   wheat with weight h (equal dollar value per contract). If the gap is negative,
   buy corn with weight 1 and short wheat with weight h (the mirrored side is our
   choice). A gap of exactly zero means no position. A weight of 1 equal to 100% of
   NAV is our choice.
7. Soybean strategy: apply the same rule to soybeans against wheat, using the
   soybean gap and the soybean hedge ratio.
8. The traded portfolio is half the corn strategy plus half the soybean strategy,
   with the two wheat legs netted. If the sum of absolute weights exceeds 2, scale
   all weights down proportionally to 2 (our choice).

Implementation notes
* The engine's prices for these futures start on 2015-01-02 (not 2012 as rule 2
  mentions), so the estimation runs from the first week of 2015, the first one the
  data holds, through the last week of 2023.
* A week runs Monday to Sunday. Its observation is its last session, and weeks
  where that session lacks any of the three prices are left out.
* The estimation is recomputed at each decision from the weekly rows dated on or
  before 2023-12-29 only. The result is the same fixed relationship each time, and
  the intercept is unaffected by any rescaling of the back-adjusted history.
* Johansen with a restricted trend: the differences and (lagged levels, t) are both
  regressed on a constant and 3 lagged differences; t counts weekly observations
  from 0. The two eigenvectors with the largest eigenvalues are kept.
* A negative hedge ratio keeps its sign.
* Decision weeks are counted in weekly observations from 2023-12-29. If the
  engine's forced initial decision falls after that date and off the schedule,
  nothing is held until the next scheduled date.
* expanding = True supplies the whole history. lookback = 2250 sessions puts the
  first engine decision shortly before 2023-12-29 for a history starting on
  2015-01-02; until that date the weights are zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CORN = "ZC=F"
SOYBEANS = "ZS=F"
WHEAT = "ZW=F"
FIRST_DECISION = pd.Timestamp("2023-12-29")  # also the end of the estimation window
LAGGED_DIFFS = 3
VECTORS = 2
HOLD_WEEKS = 4
HEDGE_WEEKS = 20
STRATEGY_SHARE = 0.5
MAX_GROSS = 2.0


def cointegrating_vectors(levels: np.ndarray) -> np.ndarray:
    """Johansen vectors (rows: corn, soybeans, wheat, trend), top 2x2 block = identity."""
    diffs = np.diff(levels, axis=0)
    n = len(levels)
    d_now = diffs[LAGGED_DIFFS:]
    lagged = [diffs[LAGGED_DIFFS - i:-i] for i in range(1, LAGGED_DIFFS + 1)]
    regressors = np.column_stack([np.ones(len(d_now)), *lagged])
    trend = np.arange(LAGGED_DIFFS + 1, n, dtype=float)
    z = np.column_stack([levels[LAGGED_DIFFS:-1], trend])

    r0 = d_now - regressors @ np.linalg.lstsq(regressors, d_now, rcond=None)[0]
    r1 = z - regressors @ np.linalg.lstsq(regressors, z, rcond=None)[0]
    t_obs = len(d_now)
    s00 = r0.T @ r0 / t_obs
    s11 = r1.T @ r1 / t_obs
    s01 = r0.T @ r1 / t_obs

    # |lambda S11 - S01' S00^-1 S01| = 0 as a symmetric eigenproblem.
    chol = np.linalg.cholesky(s11)
    middle = s01.T @ np.linalg.solve(s00, s01)
    sym = np.linalg.solve(chol, np.linalg.solve(chol, middle).T)
    _, vecs = np.linalg.eigh((sym + sym.T) / 2.0)  # ascending eigenvalues
    beta = np.linalg.solve(chol.T, vecs[:, -VECTORS:])
    return beta @ np.linalg.inv(beta[:VECTORS, :])


class Strategy(BaseStrategy):
    universe = ["ZC=F", "ZS=F", "ZW=F"]
    rebalance = "W"
    lookback = 2250
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.date < FIRST_DECISION:
            return {}
        if not ctx.is_week_end:
            return None

        closes = prices[[CORN, SOYBEANS, WHEAT]]
        weekly = closes.groupby(closes.index.to_period("W")).tail(1)
        weekly = weekly.where(weekly > 0.0).dropna()
        if weekly.empty or weekly.index[-1] != ctx.date:
            return None
        k = int((weekly.index >= FIRST_DECISION).sum()) - 1
        if k % HOLD_WEEKS != 0:
            return None

        logs = np.log(weekly.to_numpy(dtype=float))
        estimation = logs[weekly.index <= FIRST_DECISION]
        beta = cointegrating_vectors(estimation)

        returns = np.diff(logs[-(HEDGE_WEEKS + 1):], axis=0)
        wheat_dev = returns[:, 2] - returns[:, 2].mean()
        wheat_var = float(wheat_dev @ wheat_dev)
        if wheat_var <= 0.0:
            return {}

        crop_weights = []
        wheat_weight = 0.0
        for crop in range(VECTORS):  # 0 = corn, 1 = soybeans
            wheat_coef, trend_coef = beta[2, crop], beta[3, crop]
            raw = estimation[:, crop] + wheat_coef * estimation[:, 2] + trend_coef * np.arange(len(estimation))
            now = logs[-1, crop] + wheat_coef * logs[-1, 2] + trend_coef * (len(logs) - 1)
            side = float(np.sign(now - raw.mean()))
            crop_dev = returns[:, crop] - returns[:, crop].mean()
            hedge = float(crop_dev @ wheat_dev) / wheat_var
            crop_weights.append(-STRATEGY_SHARE * side)
            wheat_weight += STRATEGY_SHARE * side * hedge

        target = {CORN: crop_weights[0], SOYBEANS: crop_weights[1], WHEAT: wheat_weight}
        gross = sum(abs(w) for w in target.values())
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0
        return {t: float(w * scale) for t, w in target.items()}
