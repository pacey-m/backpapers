"""Top-3 cross-sectional momentum on the nine Select Sector SPDR ETFs.

Paper: Chan, J. and Lee, K. (2026), "QuantCortex: Auditing Financial ML
Backtests with Evaluation Contracts and Executable Checks", arXiv:2611.39297.

Rules (meta.json "rules"):
1. Universe: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY (adjusted daily closes).
2. On the last session of each month (decision date t), compute each ETF's
   momentum score as the simple return from the close 252 sessions before t to
   the close 21 sessions before t: P[t-21] / P[t-252] - 1.
3. Rank the nine ETFs by score, highest first. Break ties by ticker symbol in
   ascending alphabetical order.
4. Target weight 1/3 on each of the three highest-ranked ETFs, even if their
   scores are negative, and 0 on the other six. The portfolio is always fully
   invested, long-only, with gross exposure 1.
5. Skip any ETF that lacks 253 sessions of history at t. If fewer than three
   ETFs have a valid score, give 1/3 to each valid one among the top three and
   leave the remainder in cash, which earns nothing.
6. Between month-end rebalances, positions are not traded and their weights
   drift with prices.

Implementation notes
* Sessions, not calendar months: prices.iloc[-1] is t, so P[t-21] is
  prices.iloc[-22] and P[t-252] is prices.iloc[-253].
* An ETF has a valid score only if the window holds at least 253 rows and both
  P[t-21] and P[t-252] are finite and positive (the engine normally guarantees
  this; the check only guards against missing data).
* Ties are broken by sorting on (-score, ticker).
* The full weight vector (zeros included) is returned at every decision. The
  engine's forced first decision is not a month-end; the same rule is applied
  there with t = that session.
* lookback = 260 sessions, enough for the 253 rows the score needs.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
LOOKBACK_SESSIONS = 252
TOP_N = 3
WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        scores: list[tuple[float, str]] = []
        if len(prices) >= LOOKBACK_SESSIONS + 1:
            recent = prices.iloc[-1 - SKIP]
            past = prices.iloc[-1 - LOOKBACK_SESSIONS]
            for ticker in self.universe:
                p_recent = float(recent[ticker])
                p_past = float(past[ticker])
                if (math.isfinite(p_recent) and math.isfinite(p_past)
                        and p_recent > 0.0 and p_past > 0.0):
                    scores.append((p_recent / p_past - 1.0, ticker))

        ranked = sorted(scores, key=lambda s: (-s[0], s[1]))
        chosen = {ticker for _, ticker in ranked[:TOP_N]}
        return {t: (WEIGHT if t in chosen else 0.0) for t in self.universe}
