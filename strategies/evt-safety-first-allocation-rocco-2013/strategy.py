"""EVT tail-risk safety-first multi-asset allocation.

Paper: Rocco, M. (2013), "Extreme Value Theory in Finance: A Survey",
Journal of Economic Surveys. doi:10.1111/j.1467-6419.2012.00744.x
(The allocation rule itself is the extraction step's own choice; see meta.json.)

Rules (meta.json "rules"):
1. At each month-end, for each ETF take the last 500 daily simple returns and
   define losses as the negative of returns.
2. Set the threshold u at the 95th percentile of the 500 losses. Take the
   excesses (loss - u) over u for the losses above u.
3. Fit a generalised Pareto distribution to the excesses by the method of
   moments: xi = 0.5*(1 - mean^2/var), beta = 0.5*mean*(1 + mean^2/var).
   Cap xi to the range [0, 0.5].
4. With N=500 and Nu = the number of exceedances, compute the 99% VaR =
   u + beta/xi*(((N/Nu)*0.01)^(-xi) - 1). If xi is 0, use
   u + beta*ln((N/Nu)/0.01).
5. Compute the 99% expected shortfall ES = VaR/(1-xi) + (beta - xi*u)/(1-xi).
6. Raw weight_i = (1/ES_i) / sum_j(1/ES_j), so the weights sum to 1.
7. Portfolio tail risk is estimated as sum_i(weight_i*ES_i). If it exceeds 2%
   of NAV per day, scale all weights by 2% divided by that figure. Otherwise
   leave them unscaled, so the total never exceeds 100%.
8. The remainder is held in cash, which earns nothing. All weights are
   long-only. Hold until the next month-end.

Implementation notes
* lookback = 501 sessions gives exactly 500 daily simple returns.
* The 95th percentile uses numpy's default (linear interpolation); exceedances
  are losses strictly above u.
* The excess variance is the sample variance (ddof=1).
* From the extraction notes: an ETF without 500 valid returns is excluded; if
  there are fewer than 10 exceedances or the excess variance is 0, ES falls back
  to the empirical 99% ES of the window (mean of losses at or above the 99th
  percentile); ES is floored at a small positive number.
* The engine's forced first decision (not a month-end) uses the latest 500
  returns in the same way.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
THRESHOLD_Q = 95.0
LEVEL_P = 0.01          # 1 - 0.99
XI_MIN, XI_MAX = 0.0, 0.5
MIN_EXCEEDANCES = 10
TAIL_BUDGET = 0.02
ES_FLOOR = 1e-6


def _empirical_es(losses: np.ndarray) -> float:
    q = np.percentile(losses, 100.0 * (1.0 - LEVEL_P))
    return float(losses[losses >= q].mean())


def _evt_es(losses: np.ndarray) -> float:
    n = len(losses)
    u = float(np.percentile(losses, THRESHOLD_Q))
    excess = losses[losses > u] - u
    nu = len(excess)
    if nu < MIN_EXCEEDANCES:
        return _empirical_es(losses)
    m = float(excess.mean())
    v = float(excess.var(ddof=1))
    if not v > 0.0:
        return _empirical_es(losses)
    ratio = m * m / v
    xi = min(max(0.5 * (1.0 - ratio), XI_MIN), XI_MAX)
    beta = 0.5 * m * (1.0 + ratio)
    if xi == 0.0:
        var99 = u + beta * math.log((n / nu) / LEVEL_P)
    else:
        var99 = u + beta / xi * (((n / nu) * LEVEL_P) ** (-xi) - 1.0)
    return var99 / (1.0 - xi) + (beta - xi * u) / (1.0 - xi)


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "TLT", "IEF", "GLD", "DBC", "VNQ"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices.pct_change().iloc[-WINDOW:]
        es: dict[str, float] = {}
        for t in self.universe:
            if t not in rets.columns:
                continue
            r = rets[t].to_numpy(dtype=float)
            if len(r) < WINDOW or not np.isfinite(r).all():
                continue
            val = _evt_es(-r)
            if not math.isfinite(val):
                continue
            es[t] = max(val, ES_FLOOR)
        out = {t: 0.0 for t in self.universe}
        if not es:
            return out
        inv_sum = sum(1.0 / e for e in es.values())
        w = {t: (1.0 / e) / inv_sum for t, e in es.items()}
        tail = sum(w[t] * es[t] for t in w)
        scale = TAIL_BUDGET / tail if tail > TAIL_BUDGET else 1.0
        for t in w:
            out[t] = float(w[t] * scale)
        return out
