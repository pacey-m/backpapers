"""Myopic predictive-regression timing of stocks, bonds and bills.

Paper: Diris, B. F., Palm, F. C. and Schotman, P. C. (2014), "Long-Term
Strategic Asset Allocation: An Out-of-Sample Evaluation", Management Science.
doi:10.1287/mnsc.2014.1924

Rules (meta.json "rules"):
1. Decide on the last session of each week. Build weekly closes from the
   available history by taking every 5th session counting back from the
   decision date, and compute weekly simple returns for SPY, IEF and SHY.
   Require at least 100 weekly observations.
2. Excess return of asset i in week t is r_i,t minus the SHY return for the
   same week, for i in {SPY, IEF}.
3. Predictor for asset i at week t is its own trailing 26-week return,
   computed from the weekly closes.
4. For each asset, run an OLS regression over all available weekly pairs of
   (predictor at t-1, excess return at t), then forecast
   mu_i = a + b * (latest predictor).
5. Estimate the 2x2 covariance matrix S of the two assets' weekly excess
   returns over the same window.
6. Myopic mean-variance weights are w = (1/gamma) * inverse(S) * mu with
   gamma = 5.
7. Clip each weight to [-0.5, 1.0]. If the sum of SPY and IEF weights exceeds
   1.5, scale both down proportionally to a sum of 1.5. The SHY weight is 1
   minus the sum of the SPY and IEF weights, floored at 0.
8. Hold the targets until the next weekly decision. Trades fill at the next
   session's close.

Implementation notes
* Weekly closes are the closes at positions -1, -6, -11, ... of the window
  (lookback = 700 sessions gives 140 closes, 139 weekly returns and about 113
  regression pairs).
* "At least 100 weekly observations" is read as at least 100 weekly returns;
  with fewer, or if a regression is degenerate (zero predictor variance) or
  any input is not finite, the strategy holds SHY at 100%.
* The predictor is the asset's own price return over 26 weeks (not an excess
  return). The latest predictor is the one at the decision date.
* The covariance uses the same weeks as the regressions (sample covariance,
  ddof = 1) and is solved with a ridge of 1e-8 for numerical stability.
* Contract constraint, not in the rules: if both SPY and IEF weights are
  negative, 1 - sum could push SHY above the engine's gross limit of 2. SHY is
  then capped so that gross exposure is exactly 2. This only binds when both
  risky weights are negative.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STEP = 5
MIN_WEEKS = 100
PRED_WEEKS = 26
GAMMA = 5.0
W_MIN = -0.5
W_MAX = 1.0
SUM_CAP = 1.5
RIDGE = 1e-8
MAX_GROSS = 2.0
RISKY = ["SPY", "IEF"]
BILL = "SHY"


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "SHY"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        all_bills = {"SPY": 0.0, "IEF": 0.0, "SHY": 1.0}

        closes = prices[self.universe].iloc[::-1].iloc[::STEP].iloc[::-1]
        rets = closes.pct_change().iloc[1:]
        if len(rets) < MIN_WEEKS:
            return all_bills

        excess = rets[RISKY].sub(rets[BILL], axis=0)
        pred = closes[RISKY] / closes[RISKY].shift(PRED_WEEKS) - 1.0
        lagged = pred.shift(1).reindex(rets.index)
        mask = lagged.notna().all(axis=1) & excess.notna().all(axis=1)
        x_all = lagged[mask]
        y_all = excess[mask]
        if len(y_all) < 3:
            return all_bills

        latest = pred.iloc[-1]
        mu = np.zeros(2)
        for k, t in enumerate(RISKY):
            x = x_all[t].to_numpy(dtype=float)
            y = y_all[t].to_numpy(dtype=float)
            xd = x - x.mean()
            var_x = float((xd ** 2).sum())
            if not np.isfinite(var_x) or var_x <= 0.0:
                return all_bills
            b = float((xd * (y - y.mean())).sum()) / var_x
            a = float(y.mean()) - b * float(x.mean())
            mu[k] = a + b * float(latest[t])

        cov = np.cov(y_all.to_numpy(dtype=float).T) + RIDGE * np.eye(2)
        if not (np.all(np.isfinite(mu)) and np.all(np.isfinite(cov))):
            return all_bills
        w = np.linalg.solve(cov, mu) / GAMMA
        if not np.all(np.isfinite(w)):
            return all_bills

        w = np.clip(w, W_MIN, W_MAX)
        total = float(w.sum())
        if total > SUM_CAP:
            w = w * (SUM_CAP / total)
            total = float(w.sum())
        shy = max(0.0, 1.0 - total)
        shy = min(shy, max(0.0, MAX_GROSS - float(np.abs(w).sum())))

        return {"SPY": float(w[0]), "IEF": float(w[1]), "SHY": float(shy)}
