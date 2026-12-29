"""Winners-minus-losers momentum in US, developed ex-US and emerging markets.

Paper: 丁铭扬 (2026), "Post-Publication Decay of Classic Asset-Pricing Factors:
An Updated International Replication through 2026", Zenodo.
doi:10.5281/zenodo.24852975

Rules (meta.json "rules"):
1. Trade three regional groups separately: US (the S&P 500 members on the
   decision date), developed ex-US (EWA, EWO, EWK, EWC, EWL, EWG, EDEN, EWP,
   EFNL, EWQ, EWU, EWH, EIRL, EWI, EWJ, EWN, ENOR, ENZL, EWD, EWS) and emerging
   (EWZ, ECH, MCHI, INDA, EIDO, EWM, EWW, EPU, EPHE, EPOL, EZA, EWY, EWT, THD,
   TUR, GREK, KSA, QAT, UAE). The stock and ETF proxies are our choice. The
   paper's Developed universe is represented by the US and developed ex-US
   groups together.
2. Decide on the last session of each month, using adjusted closes.
3. For every instrument, the momentum score is its return from the month-end
   close 12 months before the decision month-end to the month-end close 1 month
   before it (close[m-1] / close[m-12] - 1), so the latest month is skipped.
   This is the usual Kenneth French prior 2-12 definition; the paper only refers
   to the library (our choice). An instrument is eligible if it has both closes
   and a price on the decision date.
4. Within each group separately, rank the eligible instruments by score.
   Winners are the top 30% and losers the bottom 30%, with the count on each
   side equal to 30% of the eligible number rounded down (the French library
   breakpoints, our choice; no size split).
5. Each group gets one third of the portfolio: +1/3 of NAV spread equally over
   its winners and -1/3 of NAV spread equally over its losers. All other
   instruments get zero weight. Total gross exposure is 2 and net exposure is
   zero (equal weighting of stocks and of groups is our choice).
6. Hold the weights until the next month-end, with no stops, filters or
   volatility scaling. If a group has fewer than 10 eligible instruments, it
   holds nothing and its third stays in cash (our choice).

Implementation notes
* The US group is every column of ``prices`` that is in neither ETF list.
* A month-end close is the last available close of each calendar month in the
  window. The decision month is m (the last row), so close[m-1] is the second
  last month and close[m-12] is the thirteenth from the end.
* The engine's forced initial decision is not a month-end; there the current,
  incomplete month stands in for month m.
* Ties in the score are broken by ticker: instruments are ordered by
  (score, ticker), losers are taken from the start and winners from the end.
* Weights are multiplied by 1 - 1e-9 so that floating-point error cannot push
  gross exposure above 2.
* lookback = 300 sessions (about 14 months) always contains the 13 month-ends.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DEVELOPED = [
    "EWA", "EWO", "EWK", "EWC", "EWL", "EWG", "EDEN", "EWP", "EFNL", "EWQ",
    "EWU", "EWH", "EIRL", "EWI", "EWJ", "EWN", "ENOR", "ENZL", "EWD", "EWS",
]
EMERGING = [
    "EWZ", "ECH", "MCHI", "INDA", "EIDO", "EWM", "EWW", "EPU", "EPHE", "EPOL",
    "EZA", "EWY", "EWT", "THD", "TUR", "GREK", "KSA", "QAT", "UAE",
]

MONTHS_BACK = 12
MONTHS_SKIPPED = 1
FRACTION = 0.30
MIN_ELIGIBLE = 10
GROUP_SHARE = 1.0 / 3.0
SAFETY = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500", *DEVELOPED, *EMERGING]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTHS_BACK + 1:
            return {}

        recent = month_end.iloc[-1 - MONTHS_SKIPPED]
        past = month_end.iloc[-1 - MONTHS_BACK]
        score = recent / past - 1.0
        score = score[np.isfinite(score) & prices.iloc[-1].notna()]

        etfs = set(DEVELOPED) | set(EMERGING)
        us = [t for t in prices.columns if t not in etfs]

        target: dict[str, float] = {}
        for group in (us, DEVELOPED, EMERGING):
            eligible = score[score.index.isin(group)]
            if len(eligible) < MIN_ELIGIBLE:
                continue
            count = int(math.floor(FRACTION * len(eligible) + 1e-9))
            # Order by ticker first, then stably by score: ties go by ticker.
            ranked = eligible.sort_index().sort_values(kind="stable")
            size = GROUP_SHARE / count * SAFETY
            for ticker in ranked.index[-count:]:
                target[ticker] = float(size)
            for ticker in ranked.index[:count]:
                target[ticker] = float(-size)
        return target
