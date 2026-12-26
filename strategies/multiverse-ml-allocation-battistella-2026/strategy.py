"""Machine-learned relative allocation across nine asset classes.

Paper: Battistella, A., Bertrand, J.-C., Coqueret, G. and McLoughlin, N. (2026),
"Inside Schrödinger's Box: The Multiverse of Multi-Asset Backtesting",
The Journal of Portfolio Management. doi:10.3905/jpm.2026.106

Rules (meta.json "rules"):
1. Universe: SPY, EFA, EEM, IEF, LQD, HYG, VNQ, DBC and GLD, using adjusted
   daily closes. Decide at the last session of each month.
2. For each ETF at any session s compute four features: the 21-session return
   P(s)/P(s-21)-1; the 63-session return P(s)/P(s-63)-1; the 12-month return
   skipping the latest month, P(s-21)/P(s-252)-1; and the standard deviation of
   the last 63 daily returns.
3. At each session s, standardise every feature across the nine ETFs: subtract
   the cross-sectional mean and divide by the cross-sectional standard deviation.
4. The training target at session s is each ETF's return over the following 21
   sessions, P(s+21)/P(s)-1, minus the average of that return across the nine
   ETFs.
5. On decision date t, build the training set from sessions s = t-21, t-26, t-31
   and so on (every 5 sessions going back) for as long as s has at least 252
   sessions of earlier prices in the available history. Pool all nine ETFs, so
   no target uses prices after t.
6. Fit a ridge regression without intercept on the pooled observations:
   beta = (X'X + lambda I)^-1 X'y, with lambda equal to 0.1 times the number of
   observations. Refit at every rebalance.
7. Predict each ETF's relative return as beta applied to its standardised
   features at date t.
8. Rank the nine predictions from 1 (lowest) to 9 (highest) and set each weight
   to (rank - 5) / 20. The weights are +20%, +15%, +10%, +5%, 0, -5%, -10%,
   -15% and -20%, so the portfolio is 50% long, 50% short and dollar-neutral.
9. Hold these weights until the next month-end. If there are fewer than 20
   training dates, or any of the nine ETFs lacks the required prices, hold no
   positions.

Implementation notes
* Only rows where all nine ETFs have prices are used. If any ETF has no price on
  the decision date itself, no positions are held.
* "Sessions" are rows of that filtered window. The decision date is position
  n-1, and training positions run n-22, n-27, ... while the position is >= 252.
* lookback = 700 sessions is the available history.
* Both standard deviations (daily returns and cross-section) are sample standard
  deviations (ddof=1). A feature with zero cross-sectional dispersion (up to
  rounding error) is set to 0 for all ETFs at that session.
* Ties in predictions are broken by universe order (stable sort): the ETF listed
  earlier gets the lower rank.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied as of that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOW = 21
MEDIUM_WINDOW = 63
LONG_WINDOW = 252
VOL_WINDOW = 63
HORIZON = 21
TRAIN_STEP = 5
MIN_TRAIN_DATES = 20
RIDGE_PER_OBS = 0.1
MIDDLE_RANK = 5
RANK_DIVISOR = 20.0
ZERO_STD = 1e-12


def standardise(feature: pd.DataFrame) -> np.ndarray:
    """Cross-sectional z-scores at each session; 0 where there is no dispersion."""
    mean = feature.mean(axis=1)
    std = feature.std(axis=1)
    z = feature.sub(mean, axis=0).div(std.where(std > ZERO_STD), axis=0)
    return z.fillna(0.0).to_numpy()


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "IEF", "LQD", "HYG", "VNQ", "DBC", "GLD"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw = prices[self.universe]
        if raw.iloc[-1].isna().any():
            return {}

        px = raw.dropna()
        n = len(px)
        train = np.arange(n - 1 - HORIZON, LONG_WINDOW - 1, -TRAIN_STEP)
        if len(train) < MIN_TRAIN_DATES:
            return {}

        features = [
            px / px.shift(SHORT_WINDOW) - 1.0,
            px / px.shift(MEDIUM_WINDOW) - 1.0,
            px.shift(SHORT_WINDOW) / px.shift(LONG_WINDOW) - 1.0,
            px.pct_change().rolling(VOL_WINDOW).std(),
        ]
        # Shape: (sessions, ETFs, features).
        z = np.stack([standardise(f) for f in features], axis=-1)

        values = px.to_numpy()
        forward = values[train + HORIZON] / values[train] - 1.0
        target = forward - forward.mean(axis=1, keepdims=True)

        x = z[train].reshape(-1, len(features))
        y = target.reshape(-1)
        penalty = RIDGE_PER_OBS * len(y)
        beta = np.linalg.solve(x.T @ x + penalty * np.eye(x.shape[1]), x.T @ y)

        predictions = z[-1] @ beta
        order = np.argsort(predictions, kind="stable")
        return {
            self.universe[int(i)]: float((rank - MIDDLE_RANK) / RANK_DIVISOR)
            for rank, i in enumerate(order, start=1)
        }
