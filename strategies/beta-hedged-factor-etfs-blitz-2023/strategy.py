"""Beta-hedged factor ETF portfolio.

Paper: Blitz, D. C. (2023), "The Cross-Section of Factor Returns",
The Journal of Portfolio Management. doi:10.3905/jpm.2023.1.556

Rules (meta.json "rules"):
1. Universe: long candidates MTUM, QUAL, VLUE, USMV; hedge instrument SPY
   (short only).
2. At each month-end, for each factor ETF compute its beta to SPY by OLS on
   the last 252 daily returns, then clip the beta to the range [0, 1.2].
3. Set each factor ETF's weight to +0.20, so the long book totals 0.80 of NAV.
4. Set the SPY weight to minus the sum over the four ETFs of 0.20 times that
   ETF's clipped beta.
5. Hold the weights until the next month-end. Any capital not invested stays
   in cash.
6. Gross exposure is at most 0.8 + 0.96 = 1.76, below the limit of 2.

Implementation notes
* Returns are simple daily returns of adjusted closes. The OLS slope is
  beta = cov(r_etf, r_spy) / var(r_spy) over the last 252 returns (253 prices).
* An ETF without 252 valid daily returns (or a zero SPY variance) gets weight 0
  and adds nothing to the hedge (from the extraction notes). The engine's late
  start normally guarantees full history, so this is only a safeguard.
* Because the betas are clipped at 0, the SPY weight is never positive.
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date's window.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FACTOR_ETFS = ["MTUM", "QUAL", "VLUE", "USMV"]
HEDGE = "SPY"
BETA_WINDOW = 252
BETA_MIN = 0.0
BETA_MAX = 1.2
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["MTUM", "QUAL", "VLUE", "USMV", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices.pct_change().iloc[-BETA_WINDOW:]
        spy = rets[HEDGE]
        out: dict[str, float] = {}
        hedge = 0.0
        for t in FACTOR_ETFS:
            pair = pd.concat([rets[t], spy], axis=1).dropna()
            if len(pair) < BETA_WINDOW:
                out[t] = 0.0
                continue
            var_spy = float(pair.iloc[:, 1].var())
            if not var_spy > 0.0:
                out[t] = 0.0
                continue
            cov = float(pair.iloc[:, 0].cov(pair.iloc[:, 1]))
            beta = min(max(cov / var_spy, BETA_MIN), BETA_MAX)
            out[t] = SLICE
            hedge += SLICE * beta
        out[HEDGE] = -float(hedge)
        return out
