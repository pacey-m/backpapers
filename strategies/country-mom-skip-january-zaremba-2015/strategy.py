"""Country composite momentum long-short.

Paper: Zaremba, A. (2015), "The January seasonality and the performance of
country-level value and momentum strategies", Copernican Journal of Finance &
Accounting 4(2), 195-209. doi:10.12775/cjfa.2015.024

Rules (meta.json "rules"):
1. At the last session of each month, sort all country ETFs that have the price
   history a signal needs. Take month-end adjusted closes P0 (the current
   month-end), P1 (one month earlier), and so on. Trade the new weights and hold
   them until the next month-end.
2. Long-term momentum signal (LtMom): P1 / P12 - 1. This is the return from
   twelve months ago to one month ago, skipping the most recent month.
3. Intermediate momentum signal (IntMom): P6 / P12 - 1. This is the return from
   twelve to seven months before the holding month (our choice of window,
   following the Novy-Marx definition the paper cites).
4. For each signal separately, compute the 20th and 80th percentiles across the
   eligible ETFs. Build a portfolio that is 100% long, equally weighted, in ETFs
   at or above the 80th percentile, and 100% short, equally weighted, in ETFs at
   or below the 20th percentile.
5. The final target weight of each ETF is the simple average of its weights in
   the LtMom and IntMom portfolios. All other ETFs get zero weight. The portfolio
   is held in every calendar month, January and December included, with no
   seasonal filter, volatility scaling or stop.

Implementation notes
* A month-end close is the close on the last session of a calendar month in the
  window. A missing value there stays missing (no earlier price is substituted).
* An ETF is eligible, for both signals, only if it has closes at P0, P1, P6 and
  P12. SPY is an ordinary member of the ranking.
* If fewer than 10 ETFs are eligible, all weights are zero (a choice made in the
  extraction step).
* Percentiles use numpy's default linear interpolation. Ties at a breakpoint are
  included in the long or short group.
* The averaged weights are not rescaled, so opposite positions net out.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for P0.
* lookback = 300 sessions always contains the 13 month-ends P0 to P12.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LT_START = 12
LT_END = 1
INT_START = 12
INT_END = 6
LOWER_PCT = 20.0
UPPER_PCT = 80.0
MIN_ELIGIBLE = 10


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWA", "EWO", "EWK", "EWZ", "EWC", "ECH", "MCHI", "COLO", "EDEN",
        "EFNL", "EWQ", "EWG", "GREK", "EWH", "INDA", "EIDO", "EIRL", "EIS", "EWI",
        "EWJ", "EWM", "EWW", "EWN", "ENZL", "ENOR", "EPU", "EPHE", "EPOL", "QAT",
        "KSA", "EWS", "EZA", "EWY", "EWP", "EWD", "EWL", "EWT", "THD", "TUR",
        "UAE", "EWU", "VNM", "ARGT",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).tail(1)
        if len(month_end) <= LT_START:
            return target

        # month_end.iloc[-1 - k] is Pk, the close k months before the decision.
        needed = month_end.iloc[[-1 - k for k in (0, LT_END, INT_END, LT_START)]]
        has_history = needed.notna().all(axis=0)
        eligible = [t for t in self.universe if bool(has_history[t])]
        if len(eligible) < MIN_ELIGIBLE:
            return target

        closes = month_end[eligible]
        lt_mom = closes.iloc[-1 - LT_END] / closes.iloc[-1 - LT_START] - 1.0
        int_mom = closes.iloc[-1 - INT_END] / closes.iloc[-1 - INT_START] - 1.0

        signals = (lt_mom, int_mom)
        share = 1.0 / len(signals)
        for signal in signals:
            low, high = np.percentile(signal.to_numpy(), [LOWER_PCT, UPPER_PCT])
            longs = signal.index[signal >= high]
            shorts = signal.index[signal <= low]
            for t in longs:
                target[t] += share / len(longs)
            for t in shorts:
                target[t] -= share / len(shorts)

        return target
