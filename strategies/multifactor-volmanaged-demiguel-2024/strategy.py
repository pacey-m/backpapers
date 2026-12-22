"""Conditional multifactor volatility-managed portfolio (ETF factor spreads).

Paper: DeMiguel, V., Martin-Utrera, A. and Uppal, R. (2024), "A Multifactor
Perspective on Volatility-Managed Portfolios", The Journal of Finance.
doi:10.1111/jofi.13395

Rules (meta.json "rules"):
1. Build five daily factor return series from ETF adjusted closes:
   SMB = IWM - SPY; HML = IWD - IWF; MOM = MTUM - SPY; QMJ = QUAL - SPY;
   LVOL = USMV - SPY (each is the difference of the two ETFs' daily returns).
2. At each month-end, estimate the conditional covariance Sigma from the last
   126 sessions of factor returns (daily). Shrink it:
   Sigma = 0.8*Sample + 0.2*diag(Sample).
3. Estimate each factor's long-run volatility sigma_long from all available
   history in the window (up to about 700 sessions). Set the expected return of
   each factor to mu_i = 0.3 * sigma_long_i / sqrt(252) per day. This assumes a
   constant unconditional Sharpe ratio of 0.3 and is not estimated from sample
   means.
4. Factor weights are v = Sigma^-1 mu. Rescale v so the ex-ante annualised
   volatility of the factor portfolio, sqrt(v' Sigma v * 252), equals 8%. Cap
   the gross factor exposure (sum |v|) at 1.5.
5. Convert factor weights to ETF weights: SMB adds +v to IWM and -v to SPY;
   HML adds +v to IWD and -v to IWF; MOM adds +v to MTUM and -v to SPY; QMJ
   adds +v to QUAL and -v to SPY; LVOL adds +v to USMV and -v to SPY. Sum the
   contributions per ETF. If the sum of absolute ETF weights exceeds 2, scale
   all weights down proportionally so it equals 2.
6. Hold the weights until the next month-end. Cash earns nothing.

Implementation notes
* Daily ETF returns are simple returns (pct_change); the first row (NaN) is
  dropped. Covariance and standard deviations use the sample estimator (ddof=1).
* Shrinkage as written keeps the diagonal unchanged and scales the
  off-diagonal covariances by 0.8.
* The gross-exposure cap of 1.5 is applied after the 8% volatility rescaling,
  by scaling v down proportionally (simplest reading); the portfolio's
  volatility is then below 8%.
* Fewer than 126 factor-return rows, a non-finite estimate or a zero-variance
  portfolio means no positions.
* lookback = 700 sessions: the window for sigma_long.
* The engine's forced first decision (not a month-end) uses the same rules.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COV_WINDOW = 126
SHRINK = 0.2
SHARPE = 0.3
TARGET_VOL = 0.08
MAX_FACTOR_GROSS = 1.5
MAX_ETF_GROSS = 2.0

# factor name: (long ETF, short ETF)
FACTORS = {
    "SMB": ("IWM", "SPY"),
    "HML": ("IWD", "IWF"),
    "MOM": ("MTUM", "SPY"),
    "QMJ": ("QUAL", "SPY"),
    "LVOL": ("USMV", "SPY"),
}


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IWD", "IWF", "MTUM", "QUAL", "USMV"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices[self.universe].pct_change().iloc[1:].dropna()
        factors = pd.DataFrame(
            {f: rets[lg] - rets[sh] for f, (lg, sh) in FACTORS.items()}
        )
        if len(factors) < COV_WINDOW:
            return {}

        recent = factors.iloc[-COV_WINDOW:].to_numpy(dtype=float)
        sample = np.cov(recent, rowvar=False, ddof=1)
        sigma = (1.0 - SHRINK) * sample + SHRINK * np.diag(np.diag(sample))

        sigma_long = factors.std(ddof=1).to_numpy(dtype=float)
        mu = SHARPE * sigma_long / math.sqrt(252.0)
        if not (np.all(np.isfinite(sigma)) and np.all(np.isfinite(mu))):
            return {}

        try:
            v = np.linalg.solve(sigma, mu)
        except np.linalg.LinAlgError:
            return {}

        port_var = float(v @ sigma @ v) * 252.0
        if not math.isfinite(port_var) or port_var <= 0.0:
            return {}
        v = v * (TARGET_VOL / math.sqrt(port_var))

        factor_gross = float(np.abs(v).sum())
        if factor_gross > MAX_FACTOR_GROSS:
            v = v * (MAX_FACTOR_GROSS / factor_gross)

        etf = {t: 0.0 for t in self.universe}
        for vi, (lg, sh) in zip(v, FACTORS.values()):
            etf[lg] += float(vi)
            etf[sh] -= float(vi)

        gross = sum(abs(w) for w in etf.values())
        if not math.isfinite(gross):
            return {}
        if gross > MAX_ETF_GROSS:
            scale = MAX_ETF_GROSS / gross
            etf = {t: w * scale for t, w in etf.items()}
        return {t: float(w) for t, w in etf.items()}
