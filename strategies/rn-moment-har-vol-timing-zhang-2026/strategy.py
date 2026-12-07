"""HAR variance timing with option-implied variance and skew (SPY proxy).

Paper: Zhang, J., Ruan, X. and Zhang, J. E. (2026), "The Role of Risk-Neutral
Moments in Forecasting Future Realised Variance: An International Perspective",
International Journal of Finance & Economics. doi:10.1002/ijfe.70328

Rules (meta.json "rules"):
1. Data: daily adjusted closes of SPY and daily closes of ^VIX and ^SKEW on NYSE
   sessions. Align all three series on common dates and forward-fill a missing
   ^VIX or ^SKEW value by at most 5 sessions.
2. Daily SPY log return r_t = ln(P_t / P_{t-1}). Daily variance proxy
   v_t = 252 * r_t^2 (annualised).
3. HAR components at session t: RV_d(t) = v_t; RV_w(t) = mean of v over sessions
   t-4..t (5 sessions); RV_m(t) = mean of v over sessions t-21..t (22 sessions).
4. Risk-neutral regressors at session t: IV2(t) = (VIX_t / 100)^2, the annualised
   implied variance. RNS(t) = (100 - SKEW_t) / 10, the Cboe mapping of the SKEW
   index to risk-neutral skewness.
5. Target at session t: FRV(t) = mean of v over the next 22 sessions t+1..t+22.
   This value is known only for sessions t that end at least 22 sessions before
   the decision date.
6. At each month-end decision date T, build the training sample from all sessions
   t in the available history (up to about 700 sessions) for which every
   regressor and FRV(t) are defined and t + 22 <= T. Fit by ordinary least
   squares FRV(t) = b0 + b1*RV_d(t) + b2*RV_w(t) + b3*RV_m(t) + b4*IV2(t)
   + b5*RNS(t). Overlapping daily observations are used.
7. Forecast: F(T) = b0 + b1*RV_d(T) + b2*RV_w(T) + b3*RV_m(T) + b4*IV2(T)
   + b5*RNS(T). Floor F(T) at 0.0025, i.e. 5% annual volatility.
8. Weight: w_SPY = mu / (gamma * F(T)), with mu = 0.06 per year and gamma = 3.
   Clip w_SPY to [0, 1.5]. The remaining 1 - w_SPY is held in cash, which earns
   nothing. When w_SPY > 1, the position is leveraged.
9. ^VIX and ^SKEW always have weight 0.
10. If fewer than 250 valid training observations exist at a decision date, set
    w_SPY = 1 (buy-and-hold) for that month.

Implementation notes
* prices are already on common NYSE sessions; ^VIX and ^SKEW are forward-filled
  with limit=5 (on a derived copy, never in place).
* FRV(t) = rolling 22-session mean of v shifted back 22 rows, so it uses only v
  up to and including T and is NaN for the last 22 sessions (t + 22 > T).
* OLS via np.linalg.lstsq with an intercept column; rows with any NaN dropped.
* If the forecast at T cannot be computed (a regressor still NaN after the
  forward-fill), the SPY position is kept unchanged (weight None, no trade); if
  no SPY position is held, w_SPY = 1.0. This avoids keeping state on self.
* lookback = 700 sessions, the "about 700" training history of rule 6.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ANN = 252.0
WEEK = 5
MONTH = 22
HORIZON = 22
FFILL_LIMIT = 5
MIN_OBS = 250
VAR_FLOOR = 0.0025
MU = 0.06
GAMMA = 3.0
MIN_WEIGHT = 0.0
MAX_WEIGHT = 1.5


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX", "^SKEW"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        signals = prices[["^VIX", "^SKEW"]].ffill(limit=FFILL_LIMIT)
        spy = prices["SPY"]

        r = np.log(spy / spy.shift(1))
        v = ANN * r ** 2
        X = pd.DataFrame(
            {
                "rv_d": v,
                "rv_w": v.rolling(WEEK).mean(),
                "rv_m": v.rolling(MONTH).mean(),
                "iv2": (signals["^VIX"] / 100.0) ** 2,
                "rns": (100.0 - signals["^SKEW"]) / 10.0,
            },
            index=prices.index,
        )
        frv = v.rolling(HORIZON).mean().shift(-HORIZON)

        train = X.assign(frv=frv).dropna()
        if len(train) < MIN_OBS:
            return {"SPY": 1.0, "^VIX": 0.0, "^SKEW": 0.0}

        x_now = X.iloc[-1]
        if not np.all(np.isfinite(x_now.to_numpy(dtype=float))):
            keep = None if "SPY" in ctx.holdings else 1.0
            return {"SPY": keep, "^VIX": 0.0, "^SKEW": 0.0}

        design = np.column_stack(
            [np.ones(len(train)), train[list(X.columns)].to_numpy(dtype=float)]
        )
        beta, *_ = np.linalg.lstsq(design, train["frv"].to_numpy(dtype=float), rcond=None)
        forecast = float(beta[0] + np.dot(beta[1:], x_now.to_numpy(dtype=float)))

        if not np.isfinite(forecast):
            keep = None if "SPY" in ctx.holdings else 1.0
            return {"SPY": keep, "^VIX": 0.0, "^SKEW": 0.0}

        forecast = max(forecast, VAR_FLOOR)
        w = min(max(MU / (GAMMA * forecast), MIN_WEIGHT), MAX_WEIGHT)
        return {"SPY": float(w), "^VIX": 0.0, "^SKEW": 0.0}
