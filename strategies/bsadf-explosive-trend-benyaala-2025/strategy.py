"""Explosive-regime (backward SADF) trend on multi-asset ETFs.

Paper: Ben Yaala, S. and Henchiri, J. E. (2025), "Detecting and analyzing
explosive bubbles and their relationship with volatility: evidence from
Tunisia", RAUSP Management Journal. doi:10.1108/rausp-05-2024-0097
(The paper only detects bubbles. The trading rule below is Backpapers' own.)

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, EFA, EEM, EWZ, INDA, EWJ, GLD, SLV, DBC, TLT, VNQ.
   Decisions are made on the last session of each week (W).
2. For each ETF, take the natural log of the adjusted close over the last 250
   sessions, ending on the decision date.
3. Compute the backward sup-ADF (BSADF) statistic. For every start index s
   such that the window [s, end] has at least 40 observations (start indices
   stepping by 5 sessions), run an ADF regression with intercept and 1 lagged
   difference: dy_t = a + b*y_{t-1} + c*dy_{t-1} + e. The ADF statistic is the
   t-statistic of b. BSADF is the maximum of these statistics over all s.
4. An ETF is in an explosive regime if BSADF > 1.6. This is a fixed
   approximation of the 95% right-tail critical value for a 250-session
   sample, and it is not bootstrapped.
5. Target weights: each ETF in an explosive regime gets +1/12 of NAV (equal
   slot, so the maximum gross exposure is 100%). All other ETFs get 0 and the
   remainder stays in cash. Positions are held while the signal stays on and
   closed when it turns off at a later weekly decision.
6. No shorting and no leverage. The portfolio is expected to be fully in cash
   a substantial share of the time, and typically only a few ETFs are held.

Implementation notes
* The window is the last 250 log closes, indexed 0..249. Start indices are
  s = 0, 5, 10, ..., 210, so the longest window (s = 0) is always included
  and the shortest has exactly 40 observations.
* For a window of n log prices the regression uses t = s+2 .. end (n - 2
  observations, 3 parameters). It is plain OLS in numpy, and the t-statistic
  of b uses the usual homoskedastic standard error with SSR / (nobs - 3).
* An ETF with fewer than 250 valid (finite, positive) closes in the window
  gets weight 0. Degenerate regressions (zero residual variance or a singular
  design) are skipped, and an ETF with no valid statistic gets weight 0.
* Simplest reading of rule 5: an ETF whose signal is on gets a target weight
  of exactly 1/12 at every weekly decision, which also trims the drift. When
  no ETF is explosive the portfolio is all cash.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
MIN_OBS = 40
STEP = 5
CRITICAL_VALUE = 1.6
SLOT = 1.0 / 12.0


def _adf_tstat(y: np.ndarray) -> float:
    """t-statistic of b in dy_t = a + b*y_{t-1} + c*dy_{t-1} + e (NaN if degenerate)."""
    dy = np.diff(y)                # dy[k] = y[k+1] - y[k]
    target = dy[1:]                # dy_t for t = 2 .. n-1
    y_lag = y[1:-1]                # y_{t-1}
    dy_lag = dy[:-1]               # dy_{t-1}
    nobs = target.shape[0]
    if nobs <= 3:
        return float("nan")
    x = np.column_stack([np.ones(nobs), y_lag, dy_lag])
    xtx = x.T @ x
    if not np.all(np.isfinite(xtx)) or np.linalg.matrix_rank(xtx) < 3:
        return float("nan")
    xtx_inv = np.linalg.inv(xtx)
    beta = xtx_inv @ (x.T @ target)
    resid = target - x @ beta
    sigma2 = float(resid @ resid) / (nobs - 3)
    var_b = sigma2 * float(xtx_inv[1, 1])
    if not (var_b > 0.0) or not math.isfinite(var_b):
        return float("nan")
    return float(beta[1]) / math.sqrt(var_b)


def _bsadf(y: np.ndarray) -> float:
    """Maximum ADF t-statistic over start indices 0, STEP, ... (windows of at least MIN_OBS)."""
    n = y.shape[0]
    best = float("nan")
    for s in range(0, n - MIN_OBS + 1, STEP):
        stat = _adf_tstat(y[s:])
        if math.isfinite(stat) and (not math.isfinite(best) or stat > best):
            best = stat
    return best


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "EFA", "EEM", "EWZ", "INDA",
                "EWJ", "GLD", "SLV", "DBC", "TLT", "VNQ"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for ticker in self.universe:
            out[ticker] = 0.0
            if ticker not in prices.columns or len(prices) < WINDOW:
                continue
            closes = prices[ticker].iloc[-WINDOW:].to_numpy(dtype=float)
            if not np.all(np.isfinite(closes)) or np.any(closes <= 0.0):
                continue
            stat = _bsadf(np.log(closes))
            if math.isfinite(stat) and stat > CRITICAL_VALUE:
                out[ticker] = SLOT
        return out
