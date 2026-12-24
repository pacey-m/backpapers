"""Downside-volatility-scaled multi-asset ETF portfolio.

Paper: Wang, F., Yan, X. S. and Zheng, L. (2020), "Should Mutual Fund Investors
Time Volatility?", Financial Analysts Journal. doi:10.1080/0015198x.2020.1822705

Rules (meta.json "rules"):
1. Universe: SPY, IWM, EFA, EEM, VNQ, TLT, LQD, GLD, DBC. Rebalance at each
   month-end close.
2. For each ETF, compute the downside volatility over the last 63 sessions:
   DV = sqrt(mean(min(r,0)^2)) * sqrt(252), where r are daily simple returns.
3. Raw weight for each ETF = (1/9) * (0.08 / DV). Cap each ETF's raw weight at
   0.25. The 8% target is the annualised downside volatility each ETF contributes.
4. If the sum of the raw weights exceeds 1.5, scale all weights down
   proportionally so that they sum to 1.5. All weights are long-only.
5. Any capital not allocated stays in cash and earns nothing.
6. Hold the weights until the next month-end. Trades execute at the next
   session's close.

Implementation notes
* The 63 daily returns are the last 63 returns in the window, so they need 64
  closes; lookback = 70 leaves a small margin.
* The mean in DV runs over all 63 returns (positive returns count as zero).
* An ETF whose DV is zero, NaN or not computable gets weight 0 (extraction note).
* The cap at 0.25 is applied before the 1.5 gross cap; with nine ETFs capped at
  0.25 the sum can reach at most 2.25, so the gross scaling can bind.
* Execution at the next session's close and the cash leg are handled by the engine.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 63
TARGET_DV = 0.08
N_ASSETS = 9
MAX_WEIGHT = 0.25
MAX_GROSS = 1.5


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "EFA", "EEM", "VNQ", "TLT", "LQD", "GLD", "DBC"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices.pct_change().iloc[-WINDOW:]
        raw: dict[str, float] = {}
        for t in self.universe:
            r = returns[t]
            if len(r) < WINDOW or r.isna().any():
                raw[t] = 0.0
                continue
            downside = r.clip(upper=0.0)
            dv = math.sqrt(float((downside ** 2).mean())) * math.sqrt(252.0)
            if not math.isfinite(dv) or dv <= 0.0:
                raw[t] = 0.0
                continue
            raw[t] = min((1.0 / N_ASSETS) * (TARGET_DV / dv), MAX_WEIGHT)

        total = sum(raw.values())
        if total > MAX_GROSS:
            scale = MAX_GROSS / total
            raw = {t: w * scale for t, w in raw.items()}
        return {t: float(w) for t, w in raw.items()}
