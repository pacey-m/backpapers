"""Delayed reversal of past winners and losers across country indices.

Paper: Bhojraj, S. and Swaminathan, B. (2006), "Macromomentum: Returns
Predictability in International Equity Indices", The Journal of Business 79(1),
429-454. doi:10.1086/497416

Rules (meta.json "rules"):
1. Decide on the last session of each month t. Take each ETF's month-end close
   as the adjusted close on the last session of each calendar month, with the
   current session as month t.
2. Form 13 cohorts, one for each formation month f = t-k with k = 12, 13, ...,
   24 months.
3. For each cohort, an ETF is eligible if it has a month-end close at f-6 and at
   f, and a close on the decision date. Its formation return is
   close(f) / close(f-6) - 1, with no skipped month.
4. Rank the eligible ETFs by formation return (ties broken by ticker in
   alphabetical order). Let N be the number eligible and q = floor(N / 4). If N
   is below 8, the cohort is not valid.
5. In each valid cohort, the q ETFs with the lowest formation returns (losers)
   each get weight +1/q, and the q with the highest (winners) each get weight
   -1/q. All others get zero. Each cohort is therefore 100% long and 100% short.
6. The target weight of each ETF is the simple average of its weights across the
   valid cohorts. Opposite positions from different cohorts net out, so gross
   exposure is at most 200% of NAV.
7. Rebalance to these target weights every month. If no cohort is valid, hold
   nothing. Uninvested capital stays in cash and earns nothing.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. Nothing is forward-filled, so an ETF without a price in month f-6 or f
  is not eligible for that cohort.
* The engine's forced initial decision is not a month-end; there the latest
  close stands in for month t.
* The ranking is ascending by formation return with alphabetical tie-breaking:
  losers are the first q names and winners the last q.
* A cohort whose months are not all in the window is skipped.
* Net weights that are only floating-point residue are set to exactly zero.
* lookback = 700 sessions covers the 31 month-ends needed (t-30 to t).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

COHORT_LAGS = range(12, 25)  # months between formation month f and decision month t
FORMATION_MONTHS = 6
MIN_ELIGIBLE = 8
FRACTION = 4  # q = floor(N / 4)
ZERO_TOLERANCE = 1e-12


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWK", "EWL",
        "EWM", "EWN", "EWO", "EWP", "EWQ", "EWS", "EWT", "EWU", "EWW", "EWY",
        "EWZ", "EZA", "FXI", "INDA", "EIDO", "THD", "TUR", "ECH", "EPOL", "EPHE",
        "EPU", "EIS", "EDEN", "EFNL", "NORW", "EIRL", "ENZL",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        tickers = sorted(self.universe)
        closes = prices[tickers]
        month_end = closes.groupby(closes.index.to_period("M")).last()
        has_close_today = closes.iloc[-1].notna()

        total = pd.Series(0.0, index=tickers)
        valid_cohorts = 0
        for lag in COHORT_LAGS:
            formation_row = len(month_end) - 1 - lag
            start_row = formation_row - FORMATION_MONTHS
            if start_row < 0:
                continue
            returns = month_end.iloc[formation_row] / month_end.iloc[start_row] - 1.0
            returns = returns[has_close_today].dropna()
            if len(returns) < MIN_ELIGIBLE:
                continue
            q = len(returns) // FRACTION
            # Stable sort of alphabetically ordered tickers breaks ties by ticker.
            ranked = returns.sort_values(kind="mergesort")
            total.loc[ranked.index[:q]] += 1.0 / q
            total.loc[ranked.index[-q:]] -= 1.0 / q
            valid_cohorts += 1

        if valid_cohorts == 0:
            return {t: 0.0 for t in self.universe}

        target = total / valid_cohorts
        return {
            t: (float(target[t]) if abs(target[t]) > ZERO_TOLERANCE else 0.0)
            for t in self.universe
        }
