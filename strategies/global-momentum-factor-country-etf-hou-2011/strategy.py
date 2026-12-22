"""Global momentum factor via country ETFs (2-12 month winners minus losers).

Paper: Hou, K., Karolyi, G. A. and Kho, B.-C. (2011), "What Factors Drive
Global Stock Returns?", Review of Financial Studies 24(8), 2527-2574.
doi:10.1093/rfs/hhr013

Rules (meta.json "rules"):
1. At each month-end, for each of the 21 ETFs compute the momentum signal: the
   return from the close 12 months earlier (about 252 sessions) to the close
   1 month earlier (about 21 sessions), skipping the most recent month.
2. Rank the ETFs by this signal. Take the top 30% (6 ETFs) as winners and the
   bottom 30% (6 ETFs) as losers.
3. Set weights: each winner +1/6 and each loser -1/6, so gross exposure is 2
   and net is 0. All others get weight 0.
4. Rebalance monthly at month-end; hold until next month-end. Skip any ETF with
   missing history in the window.

Implementation notes
* Following the extraction notes, the signal uses month-end closes: the last
  close of each calendar month in the window. The decision date's close is the
  latest "month-end" row, so signal = month_end[-2] / month_end[-13] - 1
  (close one month earlier over the close twelve months earlier).
  (The engine's forced first decision is not a month-end; there the latest
  close stands in for the current month-end, and the previous two rows are
  still real month-ends.)
* An ETF is "valid" only if it has no missing price anywhere in the window and
  a positive starting close. Per the extraction notes, each side holds
  n = round(0.3 * number of valid ETFs) ETFs (6 when all 21 are valid) at
  weight +/- 1/n, and if fewer than 10 ETFs are valid no positions are held.
  With full data (which the engine's coverage check requires) neither case
  changes the 6/6 portfolio of the rules.
* Ties in the signal are broken by ticker name, so the ranking is deterministic.
* lookback = 300 sessions (about 14 months) always contains the 13 month-ends
  needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12   # close 12 month-ends earlier
SKIP_MONTHS = 1         # close 1 month-end earlier
QUANTILE = 0.30
MIN_VALID = 10


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWQ", "EWI", "EWP",
        "EWL", "EWD", "EWN", "EWK", "EWO", "EWM", "EWW", "EWZ", "EWY", "EWT",
        "EZA",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}
        recent = month_end.iloc[-1 - SKIP_MONTHS]
        past = month_end.iloc[-1 - FORMATION_MONTHS]

        scored: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in prices.columns or prices[t].isna().any():
                continue
            start = float(past[t])
            end = float(recent[t])
            if not (start > 0.0) or not math.isfinite(end):
                continue
            signal = end / start - 1.0
            if math.isfinite(signal):
                scored.append((signal, t))

        if len(scored) < MIN_VALID:
            return {}
        n = int(round(QUANTILE * len(scored)))
        if n <= 0:
            return {}

        scored.sort(key=lambda x: (x[0], x[1]))
        losers = [t for _, t in scored[:n]]
        winners = [t for _, t in scored[-n:]]
        w = 1.0 / n
        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in winners:
            out[t] = w
        for t in losers:
            out[t] = -w
        return out
