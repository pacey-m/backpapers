"""Risk-averse (CARA) allocation over a traditional crypto core (PolitiFi proxy).

Paper: Esparcia, C., Diaz, A., Sabin, R. and Jimenez-Rodriguez, E. (2026),
"PolitiFi in the 2024 U.S. election cycle: Technical analysis of its role in
crypto portfolio diversification and efficiency", Research in International
Business and Finance. doi:10.1016/j.ribaf.2026.103698

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, XRP-USD, LTC-USD. Decide on each weekly
   rebalance date, using the last 45 daily closes up to and including that day.
2. Compute daily simple returns over the 45-day window. For each coin, mu_i is
   the mean daily return and var_i is the sample variance.
3. Raw weight w_i = max(0, mu_i / (gamma * var_i)) with gamma = 5. This is a
   diagonal-covariance approximation of CARA mean-variance optimisation with
   no shorting.
4. If the sum of raw weights exceeds 1, divide all weights by that sum.
   Otherwise keep them as they are, and the remainder stays in cash (no interest).
5. Cap each coin at 50% of NAV. After capping, do not re-scale upward.
6. Hold the target weights until the next weekly rebalance. Expect cash for
   part of the time, when recent mean returns are non-positive.

Implementation notes
* Crypto runs on the 24/7 calendar: one row per UTC day, and "W" decides on
  the last session of each week (Sunday).
* "The last 45 daily closes" is read literally: lookback = 45 closes, which
  give 44 daily simple returns. mu_i is their mean and var_i their sample
  variance (ddof = 1).
* A coin with fewer than 45 valid closes in the window, or with a zero or
  non-finite variance, gets weight 0.
* Order of operations follows the rules: raw weights, scale down if their sum
  exceeds 1, then cap each at 50% (no upward re-scaling afterwards).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 45
GAMMA = 5.0
CAP = 0.50


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-WINDOW:]
        raw: dict[str, float] = {}
        for t in self.universe:
            col = window[t] if t in window.columns else pd.Series(dtype=float)
            w = 0.0
            if len(col) >= WINDOW and int(col.notna().sum()) >= WINDOW:
                rets = col.pct_change().iloc[1:]
                mu = float(rets.mean())
                var = float(rets.var(ddof=1))
                if math.isfinite(mu) and math.isfinite(var) and var > 0.0:
                    w = max(0.0, mu / (GAMMA * var))
                    if not math.isfinite(w):
                        w = 0.0
            raw[t] = w

        total = sum(raw.values())
        if total > 1.0:
            raw = {t: w / total for t, w in raw.items()}
        return {t: float(min(w, CAP)) for t, w in raw.items()}
