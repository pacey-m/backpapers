"""30-day contrarian spread in commodity futures.

Paper: Korsos, L. F. (2026), "The Dirichlet Portfolio Model: Uncovering the
Hidden Composition of Hedge Fund Portfolios", arXiv:2612.37082.
doi:10.48550/arxiv.2612.37082

Rules (meta.json "rules"):
1. The universe is twelve commodity futures: CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F,
   ZS=F, ZW=F, LE=F, HE=F, KT=F and YO=F.
2. Every session, after the close, compute for each market R_i = the sum of its
   last 30 daily simple returns, including the decision date's return (31
   closing prices of the back-adjusted series).
3. A market is eligible only if it has all 31 closes needed; other markets get a
   weight of zero.
4. Compute m = the equal-weighted average of R_i over the eligible markets, and
   the raw score x_i = -(R_i - m).
5. Set each weight to w_i = x_i divided by the sum of |x_j| over the eligible
   markets. Gross notional exposure is therefore 1 (about 0.5 long and 0.5
   short) and net exposure is zero.
6. If fewer than two markets are eligible, or the sum of |x_j| is zero, hold no
   positions.
7. Rebalance to the new weights every session; the trades execute at the next
   session's close.

Implementation notes
* Returns are price[t] / price[t-1] - 1 on the last 31 rows, with no
  forward-filling. R_i is their arithmetic sum, not the compounded return.
* A market with a missing close among those 31 rows is ineligible. So is one
  with an undefined (non-finite) return, which only a zero price could cause.
* A full set of target weights is returned every session, with zeros for
  ineligible markets. There is no volatility scaling and no per-market cap.
* Execution at the next session's close is handled by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_DAYS = 30
CLOSES_NEEDED = RETURN_DAYS + 1
MIN_MARKETS = 2


class Strategy(BaseStrategy):
    universe = [
        "CL=F",
        "NG=F",
        "GC=F",
        "SI=F",
        "HG=F",
        "ZC=F",
        "ZS=F",
        "ZW=F",
        "LE=F",
        "HE=F",
        "KT=F",
        "YO=F",
    ]
    rebalance = "D"
    lookback = CLOSES_NEEDED

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        window = prices.iloc[-CLOSES_NEEDED:]
        if len(window) < CLOSES_NEEDED:
            return target

        returns = (window / window.shift(1) - 1.0).iloc[1:]
        eligible = window.notna().all() & np.isfinite(returns).all()
        returns = returns.loc[:, eligible]
        if returns.shape[1] < MIN_MARKETS:
            return target

        summed = returns.sum()
        score = -(summed - summed.mean())
        total = float(score.abs().sum())
        if total <= 0.0:
            return target

        for ticker, value in (score / total).items():
            target[ticker] = float(value)
        return target
