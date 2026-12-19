"""Country ETF market breadth long-short.

Paper: Zaremba, A., Szyszka, A., Karathanasopoulos, A. and Mikutowski, M.
(2019), "Herding for Profits: Market Breadth and the Cross-Section of Global
Equity Returns", Economic Modelling. doi:10.1016/j.econmod.2020.04.006

Rules (meta.json "rules"):
1. Universe: the 20 country ETFs listed in instruments. At each month-end (last
   NYSE session), use the last 21 daily close-to-close returns of each ETF.
2. Breadth score = (number of days with return > 0 minus number of days with
   return < 0) / 21. Days with exactly zero return count as neither.
3. Skip any ETF without a full 21 returns of history on the decision date. Rank
   the remaining ETFs by score, highest first. Break ties by the higher
   21-session cumulative return.
4. Let k = floor(N/3), where N is the number of ranked ETFs (6 when N=20). Go
   long the top k ETFs at equal weight, with the long leg totalling +0.5 of NAV
   (+0.5/k each).
5. Short the bottom k ETFs at equal weight, with the short leg totalling -0.5 of
   NAV (-0.5/k each). Gross exposure is 1.0 and net exposure is 0.
6. All other ETFs get weight 0. Rebalance fully at every month-end; trades
   execute at the next session's close.

Implementation notes
* Returns are simple daily returns of adjusted closes. 21 returns need the last
  22 closes; an ETF with any missing (NaN) or non-positive close among them is
  skipped (rule 3).
* Cumulative return for the tie-break is close[t] / close[t-21] - 1. Any tie
  remaining after that is broken alphabetically by ticker, so the result is
  deterministic.
* The long leg is the first k ETFs of the ranking, the short leg the last k.
* Per the extraction notes, if fewer than 6 ETFs have valid scores, the
  portfolio holds nothing. (With the full 20-ETF history this never binds.)
* The engine's forced first decision is not a month-end; the latest 22 closes
  are used there as well.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 21
LEG_GROSS = 0.5
MIN_RANKED = 6


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWY", "EWT", "EWZ",
        "EWW", "EWP", "EWI", "EWQ", "EWL", "EWD", "EWN", "INDA", "EZA", "TUR",
    ]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < WINDOW + 1:
            return out
        window = prices.iloc[-(WINDOW + 1):]

        ranked: list[tuple[float, float, str]] = []
        for t in self.universe:
            if t not in window.columns:
                continue
            closes = window[t].to_numpy(dtype=float)
            if any((not math.isfinite(c)) or c <= 0.0 for c in closes):
                continue
            rets = closes[1:] / closes[:-1] - 1.0
            ups = int((rets > 0.0).sum())
            downs = int((rets < 0.0).sum())
            score = (ups - downs) / WINDOW
            cum_ret = closes[-1] / closes[0] - 1.0
            ranked.append((score, cum_ret, t))

        n = len(ranked)
        if n < MIN_RANKED:
            return out
        ranked.sort(key=lambda x: (-x[0], -x[1], x[2]))
        k = n // 3
        if k == 0:
            return out
        for _, _, t in ranked[:k]:
            out[t] = LEG_GROSS / k
        for _, _, t in ranked[-k:]:
            out[t] = -LEG_GROSS / k
        return out
