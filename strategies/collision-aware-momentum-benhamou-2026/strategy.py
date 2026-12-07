"""Collision-aware cross-asset ETF momentum (common-mode penalty).

Paper: Benhamou, E., Ohana, J.-J., Guez, B., Setrouk, E., Saadi, C. and
Jacquot, T. (2026), "Penalize the Common Trade: A Collision-Aware Layer for
Learned Portfolios", arXiv:2611.03453.

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM, EFA, EEM, VNQ, IEF, TLT, GLD, DBC. The portfolio is
   long-only and fully invested in three of them.
2. On the last session of each week, build a weekly price series from the
   adjusted close on the last session of each completed week, up to and
   including the current decision date. Compute simple weekly returns.
3. Momentum: for each ETF, compound its last 52 weekly returns, i.e. the
   product of (1+r) minus 1, which equals price now / price 52 weeks ago - 1.
4. Common mode: compute the sample covariance matrix (ddof=1) of the last 104
   weekly returns of the ten ETFs. Take the unit eigenvector of its largest
   eigenvalue. Use the absolute value of each ETF's loading on that
   eigenvector as the collision proxy.
5. Standardize the ten momentum values cross-sectionally: subtract the
   cross-sectional mean and divide by the cross-sectional standard deviation
   (ddof=0). Standardize the ten absolute loadings the same way.
6. Score each ETF as z_momentum - 0.75 * z_loading.
7. Select the three ETFs with the highest scores. Break ties by the fixed
   universe order listed above, using a stable sort.
8. Set the target weight to 1/3 for each selected ETF and 0 for all others.
   Hold the positions until the next weekly rebalance; holdings drift with
   prices in between.

Implementation notes
* Weekly prices are the last close of each calendar week (Monday-Sunday
  periods) in the window. The decision date is the week's last session, so the
  current week's close is the latest weekly price. (The engine's one forced
  initial decision is usually mid-week; there the latest close stands in for
  the current week's close.)
* The last 105 weekly prices give the 104 returns for the covariance; the last
  53 weekly prices give the 52-week momentum.
* If fewer than 105 weekly prices are available (or any is missing), the
  portfolio holds nothing (all cash).
* If the cross-sectional std of either vector is zero, that z-vector is set to
  zeros. The eigenvector comes from numpy.linalg.eigh (column of the largest
  eigenvalue); its sign is irrelevant because absolute loadings are used.
* lookback = 560 sessions (about 111 weeks) always contains 105 weekly prices.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ", "IEF", "TLT", "GLD", "DBC"]
MOM_WEEKS = 52
COV_WEEKS = 104
PENALTY = 0.75
N_SELECT = 3


def _zscore(x: np.ndarray) -> np.ndarray:
    sd = float(np.std(x, ddof=0))
    if not np.isfinite(sd) or sd <= 0.0:
        return np.zeros_like(x)
    return (x - float(np.mean(x))) / sd


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "W"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[self.universe]
        weekly = px.groupby(px.index.to_period("W")).last()
        if len(weekly) < COV_WEEKS + 1:
            return {t: 0.0 for t in self.universe}
        weekly = weekly.iloc[-(COV_WEEKS + 1):]
        if weekly.isna().to_numpy().any():
            return {t: 0.0 for t in self.universe}

        values = weekly.to_numpy(dtype=float)
        momentum = values[-1] / values[-(MOM_WEEKS + 1)] - 1.0

        returns = values[1:] / values[:-1] - 1.0
        cov = np.cov(returns, rowvar=False, ddof=1)
        eigvals, eigvecs = np.linalg.eigh(cov)
        loading = np.abs(eigvecs[:, int(np.argmax(eigvals))])

        score = _zscore(momentum) - PENALTY * _zscore(loading)
        if not np.all(np.isfinite(score)):
            return {t: 0.0 for t in self.universe}

        order = np.argsort(-score, kind="stable")
        selected = {self.universe[i] for i in order[:N_SELECT]}
        return {t: (1.0 / N_SELECT if t in selected else 0.0) for t in self.universe}
