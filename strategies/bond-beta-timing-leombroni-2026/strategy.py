"""Treasury duration timing with the bond-stock beta.

Paper: Leombroni, M., Pflueger, C. E. and Sunderam, A. (2026), "Risk and Return
in Government Bonds", SSRN working paper 7697798. doi:10.2139/ssrn.7697798

Rules (meta.json "rules"):
1. At each month-end (last NYSE session of the month), compute daily simple
   returns of TLT and SPY over the last 252 sessions, ending on the decision date.
2. Estimate the beta of TLT on SPY by OLS: beta = covariance(TLT returns, SPY
   returns) / variance(SPY returns), using the same 252 daily observations.
3. If beta > 0, set the weight of TLT to 1.0 and of SHY to 0.0.
4. If beta <= 0, set the weight of SHY to 1.0 and of TLT to 0.0.
5. The weight of SPY is always 0 (signal only). The portfolio is always fully
   invested in one of the two bond ETFs and holds no cash.

Implementation notes
* Returns are pct_change of adjusted closes with the first NaN dropped; the
  last 252 return observations (up to and including the decision date) are used,
  which needs 253 prices. lookback = 300 leaves room to spare.
* Covariance and variance both use ddof=1, so the ratio equals the OLS slope.
* If fewer than 252 returns are available, the SPY variance is zero, or the beta
  is not finite, the strategy holds SHY at 1.0 (extraction-step note).
* The engine's forced first decision is not a month-end; the same rule is
  applied on its latest 252 returns.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252


class Strategy(BaseStrategy):
    universe = ["TLT", "SHY", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        defensive = {"TLT": 0.0, "SHY": 1.0, "SPY": 0.0}
        rets = prices[["TLT", "SPY"]].pct_change().iloc[1:]
        if len(rets) < WINDOW:
            return defensive
        window = rets.iloc[-WINDOW:]
        tlt = window["TLT"].to_numpy(dtype=float)
        spy = window["SPY"].to_numpy(dtype=float)
        if not (np.all(np.isfinite(tlt)) and np.all(np.isfinite(spy))):
            return defensive
        var_spy = float(np.var(spy, ddof=1))
        if var_spy <= 0.0:
            return defensive
        cov = float(np.cov(tlt, spy, ddof=1)[0, 1])
        beta = cov / var_spy
        if math.isfinite(beta) and beta > 0.0:
            return {"TLT": 1.0, "SHY": 0.0, "SPY": 0.0}
        return defensive
