"""Low-minus-high abnormal trading volume in sector and industry ETFs.

Paper: Lee, C. M. C. and Swaminathan, B. (2000), "Price Momentum and Trading
Volume", The Journal of Finance. doi:10.1111/0022-1082.00280

Rules (meta.json "rules"):
1. Use one daily bar per session (close and volume) for each of the 28 ETFs.
   The strategy decides at the close and orders fill at the following session's
   open.
2. Trade only on the first session of each calendar month (the current bar's
   month differs from the previous bar's month). On all other sessions return no
   change.
3. A formation date is the last session of a completed calendar month. On a
   rebalance day, use the six most recent formation dates, the latest being the
   month-end just before the current session. Data from the current session are
   not used in the signal.
4. Daily dollar volume of an ETF is its daily close multiplied by its daily share
   volume.
5. For each formation date and ETF, abnormal volume is the mean daily dollar
   volume over the 126 sessions ending on the formation date, divided by the mean
   daily dollar volume over the 252 sessions immediately before those 126.
6. An ETF is eligible on a formation date only if it has all 378 sessions of data
   needed. No past returns are used.
7. For each formation date, rank the eligible ETFs by abnormal volume. Let n be
   the number of eligible ETFs divided by three, rounded down. The n lowest form
   the long leg, each with weight +1/n. The n highest form the short leg, each
   with weight -1/n. All others get zero.
8. The target weight of each ETF is the simple average of its weights across the
   six formation-date portfolios (six overlapping monthly cohorts, each held six
   months). If fewer than six formation dates have enough data, average over
   those available. If none has at least six eligible ETFs, hold nothing.
9. Each cohort is 100% long and 100% short, so gross exposure is at most 200% of
   NAV. Offsetting positions across cohorts are netted and the result is not
   rescaled.

Implementation notes
* A formation date "has enough data" when at least six ETFs are eligible on it.
  Other formation dates are left out of the average.
* A session counts as data only if both close and volume are present and
  positive. Every one of the 378 sessions must count (rule 6).
* Close and volume are the engine's adjusted series (both adjusted for splits).
* Ranking ties are broken by ticker, alphabetically.
* Following rule 2 literally, nothing is traded on any other session, including
  the engine's forced first decision. The portfolio stays in cash until the first
  rebalance day.
* Weights are rounded to 12 decimals to remove floating-point residue from
  netting.
* lookback = 487 daily bars is the most the rules can need: 378 sessions ending
  on the oldest of the six formation dates, at most 108 sessions in the five
  calendar months up to the latest formation date, and the current session. A
  longer window would only add unused rows, and would reach back to early 2016
  sessions where some ETFs have no bar.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RECENT_SESSIONS = 126
BASE_SESSIONS = 252
WINDOW_SESSIONS = RECENT_SESSIONS + BASE_SESSIONS
COHORTS = 6
MIN_ELIGIBLE = 6
MAX_SESSIONS_IN_FIVE_MONTHS = 108


class Strategy(BaseStrategy):
    universe = [
        "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE",
        "SMH", "IGV", "IBB", "XBI", "IHI", "KBE", "KRE", "KIE", "XOP", "OIH",
        "XME", "GDX", "XHB", "ITB", "XRT", "IYT", "ITA", "IYZ",
    ]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["close", "volume"]
    lookback = WINDOW_SESSIONS + MAX_SESSIONS_IN_FIVE_MONTHS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < 2:
            return None
        month_key = np.asarray(prices.index.year * 12 + prices.index.month)
        if month_key[-1] == month_key[-2]:
            return None

        close = prices["close"][self.universe]
        volume = prices["volume"][self.universe]
        dollar = (close * volume).where((close > 0) & (volume > 0))

        # Drop the current session; its predecessor is the latest month-end.
        history = dollar.iloc[:-1]
        months = month_key[:-1]
        is_month_end = np.append(months[1:] != months[:-1], True)
        formation_rows = np.flatnonzero(is_month_end)[-COHORTS:]

        cohorts = []
        for row in formation_rows:
            cohort = self._cohort(history, int(row))
            if cohort is not None:
                cohorts.append(cohort)

        if not cohorts:
            return {t: 0.0 for t in self.universe}
        return {
            t: round(sum(c.get(t, 0.0) for c in cohorts) / len(cohorts), 12)
            for t in self.universe
        }

    def _cohort(self, dollar: pd.DataFrame, row: int) -> dict[str, float] | None:
        """Long-short portfolio formed at position ``row``, or None if too thin."""
        start = row + 1 - WINDOW_SESSIONS
        if start < 0:
            return None
        window = dollar.iloc[start:row + 1]
        complete = window.notna().all()
        ratio = window.iloc[BASE_SESSIONS:].mean() / window.iloc[:BASE_SESSIONS].mean()

        ranked = sorted((float(ratio[t]), t) for t in self.universe if complete[t])
        if len(ranked) < MIN_ELIGIBLE:
            return None
        n = len(ranked) // 3
        cohort = {t: 1.0 / n for _, t in ranked[:n]}
        cohort.update({t: -1.0 / n for _, t in ranked[-n:]})
        return cohort
