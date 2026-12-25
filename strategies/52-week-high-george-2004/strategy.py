"""52-week high momentum.

Paper: George, T. J. and Hwang, C.-Y. (2004), "The 52-Week High and Momentum
Investing", The Journal of Finance 59(5), 2145-2176.
doi:10.1111/j.1540-6261.2004.00695.x

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted daily closes of the
   S&P 500 members on that decision date.
2. A cohort is formed for each of the six most recent month-ends: the current
   one and the five before it.
3. For each cohort's formation month-end f, compute for every current member the
   ratio of its close on f to its highest daily close over the 252 sessions
   ending on f (f included). The ratio is at most 1.
4. A stock is eligible for a cohort only if it has a valid close on f, at least
   252 sessions of price history up to f with no more than 5 missing closes in
   that window, and a valid close on the current decision date.
5. Rank the eligible stocks of each cohort by the ratio, highest first, breaking
   ties by ticker in alphabetical order. With N eligible stocks,
   K = floor(0.3 x N). The K highest are the winners and the K lowest are the
   losers.
6. In each cohort, give every winner a weight of +(1/6)/K and every loser a
   weight of -(1/6)/K. No month is skipped between formation and holding.
7. A stock's target weight is the sum of its weights across the six cohorts, so
   opposite positions net out. The long side and the short side are each at most
   100% of NAV, and gross exposure is at most 200%.
8. Stocks that are not members on the decision date get zero weight. If a cohort
   cannot be formed for lack of history, average over the cohorts that can be
   formed, giving each an equal share. Uninvested cash earns nothing.

Implementation notes
* Month-ends are the last row of each calendar month in the price window; the
  decision date is the latest one. (On the engine's forced initial decision,
  which is not a month-end, the decision date stands in for the current one.)
* "At least 252 sessions of price history up to f" is read as: the 252-row window
  ending on f exists and the stock has a close on or before its first session.
  At most 5 closes may be missing inside the window. Nothing is forward-filled.
* A cohort is not formed if the window holds fewer than 252 rows up to f, or if
  K < 1.
* Gross exposure is scaled to just under 200% only if it would reach that limit,
  to guard against floating-point rounding. Netting residues below 1e-12 are
  treated as zero.
* lookback = 400 sessions covers the 252-session window of the oldest cohort.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COHORTS = 6
HIGH_WINDOW = 252
MAX_MISSING = 5
TAIL_TENTHS = 3          # winners and losers are each 3/10 of eligible stocks
GROSS_LIMIT = 1.999999   # just inside the 200% cap
ZERO_TOL = 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_ends = np.flatnonzero(~months.duplicated(keep="last"))
        today = prices.iloc[-1]

        cohorts: list[tuple[pd.Index, pd.Index]] = []
        for end in month_ends[-COHORTS:]:
            start = int(end) - HIGH_WINDOW + 1
            if start < 0:
                continue
            window = prices.iloc[start:int(end) + 1]
            close_f = window.iloc[-1]
            eligible = (
                close_f.notna()
                & today.notna()
                & prices.iloc[:start + 1].notna().any()
                & (window.isna().sum() <= MAX_MISSING)
            )
            names = prices.columns[eligible.to_numpy()]
            ratio = close_f[names] / window[names].max()
            # Alphabetical first, then a stable sort, so ties go by ticker.
            ranked = ratio.sort_index().sort_values(ascending=False, kind="stable")
            k = len(ranked) * TAIL_TENTHS // 10
            if k < 1:
                continue
            cohorts.append((ranked.index[:k], ranked.index[-k:]))

        if not cohorts:
            return {}

        share = 1.0 / len(cohorts)
        total = pd.Series(0.0, index=prices.columns)
        for winners, losers in cohorts:
            total.loc[winners] += share / len(winners)
            total.loc[losers] -= share / len(losers)

        gross = float(total.abs().sum())
        if gross > GROSS_LIMIT:
            total = total * (GROSS_LIMIT / gross)

        return {t: float(w) for t, w in total.items() if abs(w) > ZERO_TOL}
