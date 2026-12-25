"""Country equity momentum, winners minus losers.

Paper: Asness, C. S., Liew, J. M. and Stevens, R. L. (1997), "Parallels Between
the Cross-Sectional Predictability of Stock and Country Returns", The Journal of
Portfolio Management. doi:10.3905/jpm.1997.409606

Rules (meta.json "rules"):
1. Universe: 18 country ETFs: SPY, EWA, EWO, EWK, EWC, EDEN, EWQ, EWG, EWH, EWI,
   EWJ, EWN, ENOR, EWS, EWP, EWD, EWL, EWU.
2. Rebalance at the last session of each month. Take each ETF's month-end
   adjusted close (the last close in each calendar month, the current month-end
   included).
3. Momentum signal for each ETF: the month-end close one month ago divided by
   the month-end close twelve months ago, minus 1. This is an 11-month return
   that skips the most recent month.
4. An ETF is eligible only if both of those month-end closes and the current
   close exist. Let N be the number of eligible ETFs and k the integer part of
   N/3 (k = 6 when all 18 are eligible). If N is below 9, hold nothing.
5. Rank the eligible ETFs by the signal. Break ties by ticker in alphabetical
   order.
6. Go long the k highest-ranked ETFs at a weight of +1/k each (long leg 100% of
   NAV).
7. Go short the k lowest-ranked ETFs at a weight of -1/k each (short leg 100% of
   NAV).
8. All other ETFs get zero weight. Gross exposure is 200% and net exposure is
   zero. Weights are held until the next month-end.

Implementation notes
* With month-end closes m, where m[-1] is the current month, the signal is
  m[-2] / m[-13] - 1, so at least 13 month-ends are needed. With fewer, nothing
  is held. lookback = 300 sessions always contains them.
* Ranking is by signal from high to low, with equal signals in alphabetical
  order. The long leg is the first k of that list and the short leg the last k.
* Each leg is scaled by 0.999999 so that floating-point rounding cannot push
  gross exposure above the 200% limit.
* The engine's forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS_BACK = 12
MONTHS_SKIPPED = 1
MIN_ELIGIBLE = 9
LEG_GROSS = 0.999999


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWA", "EWO", "EWK", "EWC", "EDEN", "EWQ", "EWG", "EWH",
        "EWI", "EWJ", "EWN", "ENOR", "EWS", "EWP", "EWD", "EWL", "EWU",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTHS_BACK + 1:
            return {}

        recent = month_end.iloc[-1 - MONTHS_SKIPPED]
        past = month_end.iloc[-1 - MONTHS_BACK]
        signal = recent / past - 1.0
        current = prices.iloc[-1]

        eligible = [
            t for t in self.universe
            if pd.notna(signal[t]) and pd.notna(current[t])
        ]
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        k = len(eligible) // 3
        ranked = sorted(eligible, key=lambda t: (-float(signal[t]), t))
        leg_weight = LEG_GROSS / k

        target = {t: leg_weight for t in ranked[:k]}
        target.update({t: -leg_weight for t in ranked[-k:]})
        return target
