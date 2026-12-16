"""Corporate bond ETF kurtosis premium (high minus low).

Paper: Duarte, D., Caglayan, M. O., Duarte, V. and Acheampong, E. (2026),
"Kurtosis Premium and the Cross-Section of Corporate Bond Returns", SSRN
working paper. doi:10.2139/ssrn.7786961

Rules (meta.json "rules"):
1. At each month-end, compute for each of the 10 ETFs the sample excess
   kurtosis (Fisher, bias-uncorrected is fine) of its daily simple returns over
   the last 63 sessions.
2. Skip an ETF if it has fewer than 63 return observations or any missing price
   in that window.
3. Rank the available ETFs by kurtosis. Go long the 3 highest-kurtosis ETFs at
   equal weight, 1/6 each (total +0.5). Go short the 3 lowest-kurtosis ETFs at
   equal weight, -1/6 each (total -0.5).
4. If fewer than 6 ETFs are available, hold cash.
5. Hold until the next month-end rebalance. The strategy is always invested
   long-short, with gross exposure 1 and net exposure about 0.

Implementation notes
* The window is the last 64 closes up to and including the decision date,
  which give 63 daily simple returns (pct_change).
* Kurtosis is pandas ``Series.kurt()``: Fisher excess kurtosis with the usual
  small-sample bias correction (the rules allow either form). An ETF whose
  kurtosis is undefined (e.g. constant prices) or whose returns are not finite
  is treated as unavailable.
* Ties in kurtosis are broken by the ticker order of ``universe`` (stable sort).
* ETFs not selected get weight 0.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied there to the latest 63 returns.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 63          # daily returns in the kurtosis window
N_SIDE = 3           # ETFs per leg
LEG_WEIGHT = 1.0 / 6.0
MIN_AVAILABLE = 6


class Strategy(BaseStrategy):
    universe = ["LQD", "VCIT", "VCSH", "VCLT", "IGSB", "IGIB", "HYG", "JNK", "SJNK", "SHYG"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(WINDOW + 1):]
        kurt: dict[str, float] = {}
        for t in self.universe:
            if t not in window.columns:
                continue
            p = window[t]
            if len(p) < WINDOW + 1 or p.isna().any():
                continue
            rets = p.pct_change().iloc[1:]
            if len(rets) < WINDOW or not np.isfinite(rets.to_numpy()).all():
                continue
            k = float(rets.kurt())
            if np.isfinite(k):
                kurt[t] = k

        out = {t: 0.0 for t in self.universe}
        if len(kurt) < MIN_AVAILABLE:
            return out

        k_series = pd.Series(kurt, dtype=float)  # insertion order = universe order
        high = k_series.sort_values(ascending=False, kind="mergesort").index[:N_SIDE]
        low = k_series.sort_values(ascending=True, kind="mergesort").index[:N_SIDE]
        for t in high:
            out[t] = LEG_WEIGHT
        for t in low:
            out[t] = -LEG_WEIGHT
        return out
