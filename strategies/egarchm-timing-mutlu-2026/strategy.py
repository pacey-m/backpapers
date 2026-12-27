"""Turkish equity timing on the volatility risk premium (EGARCH-in-Mean).

Paper: Mutlu, S. (2026), "Borsa İstanbul geleneksel, sürdürülebilirlik, katılım
ve kurumsal yönetim endekslerinde risk-getiri ilişkisi: EGARCH-M yaklaşımıyla
karşılaştırmalı bir analiz", Business and Management Studies: An International
Journal 14(5), 2242-2256. doi:10.15295/bmij.v14i5.2886

Rules (meta.json "rules"):
1. Decide on the last session of each week. Take the last 601 daily adjusted
   closes of TUR up to and including that date and compute 600 daily log
   returns. If fewer are available, hold cash.
2. Subtract the mean of those 600 returns from each one to get residuals e, and
   let s2 be the sample variance of the 600 returns.
3. Run an EGARCH(1,1) variance filter over the residuals:
   ln(h[t+1]) = omega + alpha*|z[t]| + gamma*z[t] + beta*ln(h[t]), with
   z[t] = e[t]/sqrt(h[t]). Use alpha = 0.21553, gamma = -0.18983,
   beta = 0.85725 and omega = (1 - beta)*ln(s2) - alpha*sqrt(2/pi). Start with
   h[1] = s2.
4. The filter gives one-step-ahead volatility forecasts sqrt(h). The current
   signal is the forecast for the session after the decision date, sqrt(h[601]).
5. Compare the current forecast with the median of the most recent 504
   forecasts, including the current one.
6. If the current forecast is strictly above that median, hold 100% of NAV long
   in TUR. Otherwise hold cash.
7. The strategy is expected to be out of the market about half of the time.

Implementation notes
* The 600 residuals are e[1..600] and the recursion yields h[2..601], so the
  504 forecasts in the median are sqrt(h[98..601]).
* s2 uses ddof=1.
* Missing closes are dropped before the last 601 are taken; cash is held if
  fewer than 601 remain, or if s2 is not positive.
* Rule 7 describes the expected behaviour and is not enforced.
* The engine's one forced initial decision applies the same rule, even if it is
  not the last session of a week.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_CLOSES = 601
MEDIAN_WINDOW = 504
ALPHA = 0.21553
GAMMA = -0.18983
BETA = 0.85725


class Strategy(BaseStrategy):
    universe = ["TUR"]
    rebalance = "W"
    lookback = N_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices["TUR"].dropna().iloc[-N_CLOSES:]
        if len(closes) < N_CLOSES:
            return {"TUR": 0.0}

        returns = np.diff(np.log(closes.to_numpy(dtype=float)))
        residuals = returns - returns.mean()
        s2 = float(returns.var(ddof=1))
        if not s2 > 0.0:
            return {"TUR": 0.0}

        omega = (1.0 - BETA) * math.log(s2) - ALPHA * math.sqrt(2.0 / math.pi)
        log_h = math.log(s2)  # h[1]
        forecasts: list[float] = []  # sqrt(h[2]) ... sqrt(h[601])
        for e in residuals.tolist():
            z = e / math.exp(0.5 * log_h)
            log_h = omega + ALPHA * abs(z) + GAMMA * z + BETA * log_h
            forecasts.append(math.exp(0.5 * log_h))

        current = forecasts[-1]
        median = float(np.median(forecasts[-MEDIAN_WINDOW:]))
        return {"TUR": 1.0 if current > median else 0.0}
