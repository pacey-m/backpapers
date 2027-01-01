"""Betting against beta in Treasury futures.

Paper: Frazzini, A. and Pedersen, L. H. (2014), "Betting against beta",
Journal of Financial Economics 111(1), 1-25. doi:10.1016/j.jfineco.2013.10.005

Rules (meta.json "rules"):
1. Universe: the five US Treasury futures ZT=F, ZF=F, ZN=F, ZB=F and UB=F
   (front contracts). Their returns are treated as excess returns, so no
   risk-free rate is subtracted.
2. At the last session of each month, take each future's month-end price and
   compute simple monthly returns between consecutive month-ends. Use the most
   recent 36 monthly returns, or all that the price window holds if fewer. At
   least 12 are required; otherwise hold nothing. Do not use a partial month.
3. The bond market return of each month is the equal-weighted average of the
   five futures' returns in that month.
4. For each future, regress its monthly return by ordinary least squares, with
   an intercept, on the market return of the same month and of the previous
   month. The beta is the sum of the two slopes. No shrinkage towards 1.
5. Rank the five betas in ascending order (rank 1 = lowest). Let d = rank minus
   the average rank, and k = 2 / sum of |d|. The low-beta portfolio has weights
   k*max(-d, 0) and the high-beta portfolio has weights k*max(d, 0).
6. Compute each portfolio's beta as the weighted sum of its members' betas: bL
   and bH. Go long the low-beta portfolio with weights multiplied by 1/bL and
   short the high-beta portfolio with weights multiplied by 1/bH. If bL or bH is
   not positive, hold nothing.
7. If the sum of absolute weights exceeds 2, multiply all weights by 2 divided by
   that sum. Hold until the next month-end, then recompute.

Implementation notes
* A month-end price is the last close of each calendar month in the window. The
  first month in the window may be cut off at its start, but its last close is
  still a true month-end, so it serves as a starting price.
* On a decision date that is not a month-end (the engine's forced first
  decision), the current, partial month is dropped.
* lookback = 700 sessions holds about 33 monthly returns.
* With N monthly returns the regression, which uses one lag of the market, has
  N - 1 observations.
* Ties in the beta ranking are broken by universe order.
* The gross limit is applied with a negligible margin (1e-12) so that
  floating-point rounding cannot push the sum above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_MONTHS = 36
MIN_MONTHS = 12
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-12


class Strategy(BaseStrategy):
    universe = ["ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe]
        month_end = closes.groupby(closes.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]

        returns = (month_end / month_end.shift(1) - 1.0).dropna().iloc[-MAX_MONTHS:]
        if len(returns) < MIN_MONTHS:
            return {}

        betas = self._betas(returns.to_numpy(dtype=float))
        if not np.isfinite(betas).all():
            return {}

        # Rank 1 = lowest beta; a stable sort keeps universe order for ties.
        order = np.argsort(betas, kind="stable")
        ranks = np.empty(len(betas))
        ranks[order] = np.arange(1, len(betas) + 1)
        d = ranks - ranks.mean()
        k = 2.0 / np.abs(d).sum()
        low = k * np.maximum(-d, 0.0)
        high = k * np.maximum(d, 0.0)

        beta_low = float(low @ betas)
        beta_high = float(high @ betas)
        if beta_low <= 0.0 or beta_high <= 0.0:
            return {}

        target = low / beta_low - high / beta_high
        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross) * (1.0 - ROUNDING_MARGIN)

        return {t: float(w) for t, w in zip(self.universe, target)}

    @staticmethod
    def _betas(returns: np.ndarray) -> np.ndarray:
        """Sum of the slopes on the same-month and previous-month market return."""
        market = returns.mean(axis=1)
        design = np.column_stack(
            [np.ones(len(market) - 1), market[1:], market[:-1]]
        )
        coefs = np.linalg.lstsq(design, returns[1:], rcond=None)[0]
        return coefs[1] + coefs[2]
