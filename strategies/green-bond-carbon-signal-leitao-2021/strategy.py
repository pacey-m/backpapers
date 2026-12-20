"""Green bond lead signal for the carbon market.

Paper: Leitao, J. C. C., Ferreira, J. and Santibanez Gonzalez, E. D. R. (2021),
"Green bonds, sustainable development and environmental policy in the European
Union carbon market", Business Strategy and the Environment.
doi:10.1002/bse.2733

Rules (meta.json "rules"):
1. Decide on the last session of each week. Trade only KRBN, with weight +1, -1
   or 0.
2. Compute 20-session simple returns for GRNB, AGG and DBE, and 20-session
   realised volatility of KRBN daily returns.
3. High-volatility regime: the current 20-session KRBN realised volatility is
   above the median of its own 20-session volatility over the previous 250
   sessions (needs at least 250 sessions of history). Otherwise the regime is
   low volatility.
4. Low-volatility regime: score = r_GRNB - r_AGG. High-volatility regime:
   score = r_GRNB - r_AGG - r_DBE.
5. If score > 0, set KRBN weight to +1.0. If score < 0, set it to -1.0. If score
   equals 0 exactly or any input is missing, hold cash.
6. The weight is 0 for GRNB, AGG and DBE. Uninvested cash earns nothing. Orders
   execute at the next session's close.

Implementation notes
* 20-session simple return = close[t] / close[t-20] - 1 (21 closes).
* 20-session realised volatility = sample standard deviation (ddof=1) of the
  last 20 daily KRBN returns. It is not annualised; the scale does not affect
  the comparison with its own median.
* Per the extraction notes, the median is taken over the last 250 values of the
  rolling 20-session volatility series, including the current value. That
  needs 250 + 20 = 270 closes; with fewer (or any NaN in the inputs) the
  strategy holds cash.
* The full target (KRBN +1/-1/0, the signal tickers 0) is returned at every
  weekly decision.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RET_WINDOW = 20
VOL_WINDOW = 20
MEDIAN_WINDOW = 250
TRADED = "KRBN"
SIGNAL_ONLY = ["GRNB", "AGG", "DBE"]


class Strategy(BaseStrategy):
    universe = ["KRBN", "GRNB", "AGG", "DBE"]
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < MEDIAN_WINDOW + VOL_WINDOW:
            return out

        # 20-session simple returns of the signal tickers.
        rets: dict[str, float] = {}
        for t in SIGNAL_ONLY:
            now = float(prices[t].iloc[-1])
            then = float(prices[t].iloc[-1 - RET_WINDOW])
            if not (math.isfinite(now) and math.isfinite(then)) or then <= 0.0:
                return out
            rets[t] = now / then - 1.0

        # KRBN 20-session realised volatility and its 250-value median (incl. current).
        daily = prices[TRADED].pct_change()
        vol = daily.rolling(VOL_WINDOW).std().iloc[-MEDIAN_WINDOW:]
        if len(vol) < MEDIAN_WINDOW or vol.isna().any():
            return out
        current_vol = float(vol.iloc[-1])
        high_vol = current_vol > float(vol.median())

        score = rets["GRNB"] - rets["AGG"]
        if high_vol:
            score -= rets["DBE"]
        if not math.isfinite(score):
            return out

        if score > 0.0:
            out[TRADED] = 1.0
        elif score < 0.0:
            out[TRADED] = -1.0
        return out
