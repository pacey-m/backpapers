"""Bitcoin volatility timing with a realised-variance forecast.

Paper: Liu, Z. F. (2026), "The gap between BITVX and DVOL: Evidence from Bitcoin
ETF options", Finance Research Letters. doi:10.1016/j.frl.2026.111253

Rules (meta.json "rules"):
1. Data: daily UTC closes of BTC-USD. Daily log return r_t = ln(P_t / P_{t-1}).
   Daily variance proxy v_t = r_t squared.
2. Rebalance on the last session of each week, using data up to and including
   that day.
3. For each day s, define three predictors: v_s; the mean of v over the 7 days
   ending at s; and the mean of v over the 30 days ending at s. The target is the
   mean of v over days s+1 to s+30.
4. On each rebalance date t, fit an ordinary least squares regression with an
   intercept of the target on the three predictors. Use every day s in the
   available history (at most about 700 days) that has a full 30-day predictor
   window and a target ending no later than t.
5. Apply the fitted coefficients to the predictors at t to forecast average
   daily variance over the next 30 days. Multiply by 365 to annualise it.
6. If there are fewer than 250 regression observations, or the forecast is zero
   or negative, use 365 times the mean of v over the last 30 days as the
   forecast instead.
7. Set the BTC-USD weight to 0.48 / (3 x annualised variance forecast). This is
   a mean-variance investor with risk aversion 3 and a constant expected annual
   excess return of 48%, so the weight is 100% when forecast volatility is 40%.
8. Limit the weight to between 0 and 1.5. The rest of the capital is held in
   cash, and a weight above 1 is borrowed. The position is long only and is
   never fully out of the market; only its size changes.

Implementation notes
* lookback = 700 days of closes (699 returns), which gives up to 640 regression
  observations. "Days" are rows of the price window.
* The target at s is the 30-day mean of v ending at s+30. The window ends at t,
  so every target that exists ends no later than t.
* With fewer than 30 returns no forecast or fallback can be computed, and the
  weight is 0.
* If the fallback variance is itself zero (30 flat closes), the weight is the
  1.5 cap, the limit of rule 7 as the variance goes to zero.
* The engine's one forced initial decision need not be a week end; it uses the
  same calculation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
WEEK = 7
MONTH = 30
HORIZON = 30
MIN_OBS = 250
DAYS_PER_YEAR = 365.0
EXPECTED_RETURN = 0.48
RISK_AVERSION = 3.0
MIN_WEIGHT = 0.0
MAX_WEIGHT = 1.5


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        v = (np.log(close / close.shift(1)) ** 2).dropna()
        if len(v) < MONTH:
            return {TICKER: 0.0}

        table = pd.DataFrame(
            {
                "day": v,
                "week": v.rolling(WEEK).mean(),
                "month": v.rolling(MONTH).mean(),
            }
        )
        target = table["month"].rolling(1).mean().shift(-HORIZON)
        usable = table["month"].notna() & target.notna()

        forecast = 0.0
        if int(usable.sum()) >= MIN_OBS:
            x = table.loc[usable].to_numpy()
            design = np.column_stack([np.ones(len(x)), x])
            coef = np.linalg.lstsq(design, target.loc[usable].to_numpy(), rcond=None)[0]
            latest = np.concatenate([[1.0], table.iloc[-1].to_numpy()])
            forecast = float(latest @ coef) * DAYS_PER_YEAR

        if not np.isfinite(forecast) or forecast <= 0.0:
            forecast = float(v.iloc[-MONTH:].mean()) * DAYS_PER_YEAR
        if forecast <= 0.0:
            return {TICKER: MAX_WEIGHT}

        weight = EXPECTED_RETURN / (RISK_AVERSION * forecast)
        return {TICKER: float(min(max(weight, MIN_WEIGHT), MAX_WEIGHT))}
