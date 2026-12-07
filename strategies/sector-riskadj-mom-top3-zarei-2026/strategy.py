"""Risk-adjusted sector momentum, top 3 (Select Sector SPDRs).

Paper: Zarei, M., MohammadpourAzari, A. and Habibi, M. (2026), "Conformal Risk
Certificates for Portfolio Optimization Under Uncertainty: A Gated
Reinforcement-Learning Approach", arXiv:2611.14699. The rule below is one of
the paper's classical benchmarks.

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLY, XLV. Decisions are made
   every trading session using adjusted closes up to and including that session.
2. For each ETF, compute the 60-session return as close(t) / close(t-60) - 1.
3. For each ETF, compute the 20-session volatility as the sample standard
   deviation (ddof=1) of the last 20 simple daily returns, ending at t. Do not
   annualise it.
4. Score = 60-session return divided by 20-session volatility. ETFs with
   insufficient history or zero/NaN volatility are excluded from the ranking.
5. Rank the ETFs by score, highest first, and select the top three. Ties are
   broken by ticker order.
6. Target weights: 1/3 of NAV in each of the three selected ETFs and 0 in the
   other six. The portfolio is long-only and fully invested, with no cash and
   no leverage.
7. Return the full target weights every day. The engine trades the differences
   at the next session's close.

Implementation notes
* close(t-60) is the row 60 sessions before the last one, so 61 closes are
  needed. With fewer than 61 rows, the strategy holds nothing (all weights 0).
* The 20 daily returns come from pct_change on the last 21 closes.
* "Ticker order" for ties is read as alphabetical order of the ticker symbol.
* Per rule 7 the full 1/3 targets are returned every session, so the engine
  also trades away the small drift from equal weight each day (a small
  rebalancing cost), not only when the top-3 membership changes.
* If fewer than three ETFs have a valid score (does not happen with this
  universe once history is available), the valid ones get 1/3 each and the
  remainder sits in cash.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_WINDOW = 60
VOL_WINDOW = 20
TOP_N = 3
WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLY", "XLV"]
    rebalance = "D"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < MOM_WINDOW + 1:
            return out

        scored: list[tuple[float, str]] = []
        for t in self.universe:
            col = prices[t]
            now = float(col.iloc[-1])
            past = float(col.iloc[-(MOM_WINDOW + 1)])
            if not (math.isfinite(now) and math.isfinite(past)) or past <= 0.0:
                continue
            rets = col.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
            if rets.isna().any():
                continue
            vol = float(rets.std(ddof=1))
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            score = (now / past - 1.0) / vol
            if math.isfinite(score):
                scored.append((score, t))

        scored.sort(key=lambda s: (-s[0], s[1]))
        for _, t in scored[:TOP_N]:
            out[t] = WEIGHT
        return out
