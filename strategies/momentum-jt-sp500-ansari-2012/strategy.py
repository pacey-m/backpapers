"""Jegadeesh-Titman momentum (India paper) on S&P 500 stocks.

Paper: Ansari, V. A. and Khan, S. (2012), "Momentum anomaly: evidence from
India", Managerial Finance. doi:10.1108/03074351211193730

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each month-end decision date, using
   adjusted daily closes.
2. At each month-end, for each stock with full history, compute the formation
   return as close(t-21 sessions) / close(t-147 sessions) - 1. This is a
   6-month (126-session) window that skips the most recent month (21 sessions).
3. Rank stocks by this return. Cohort weights: +1/N_long on each stock in the
   top decile (long side sums to +1) and -1/N_short on each stock in the bottom
   decile (short side sums to -1), with equal weights within each side.
4. Holding period K=6 months with overlapping cohorts: the target portfolio is
   the average of the cohort weight vectors formed at the current month-end and
   the previous 5 month-ends. Each cohort is recomputed from prices as of its
   own month-end, using the same stock universe as today's columns. Stocks
   missing from the current universe get weight 0.
5. Gross exposure is at most 2 (1 long, 1 short). No cash interest is assumed.
   Rebalance monthly, with trades executed at the next session close.

Implementation notes
* Month-ends are the last row of each calendar month in the window; the
  decision date (last row) is the current month-end. The engine's forced first
  decision is not a month-end; there the latest row stands in for it.
* Cohort i uses the month-end i months earlier (i = 0..5), at row position p:
  formation return = close[p-21] / close[p-147] - 1, only for today's columns
  with a positive price at both offsets.
* Decile size is max(1, floor(n / 10)) where n is the number of stocks with a
  valid signal; a cohort with fewer than 50 valid stocks is skipped.
* Ties are broken deterministically by ticker (stable sort after sorting by
  ticker name).
* The target is the average over the available cohorts (divided by 6 once all
  six exist). A pure floating-point guard rescales if gross exceeds 2 by
  rounding error.
* lookback = 300 sessions: the oldest cohort (about 105 sessions back) needs
  147 more sessions of history.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
FORMATION_START = 147
HOLD_MONTHS = 6
DECILE = 10
MIN_STOCKS = 50
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def _cohort(self, prices: pd.DataFrame, p: int) -> dict[str, float] | None:
        if p - FORMATION_START < 0:
            return None
        recent = prices.iloc[p - SKIP]
        start = prices.iloc[p - FORMATION_START]
        mask = recent.notna() & start.notna() & (recent > 0) & (start > 0)
        if int(mask.sum()) < MIN_STOCKS:
            return None
        sig = (recent[mask] / start[mask] - 1.0).sort_index().sort_values(kind="mergesort")
        n = len(sig)
        k = max(1, n // DECILE)
        out: dict[str, float] = {}
        for t in sig.index[:k]:
            out[t] = out.get(t, 0.0) - 1.0 / k
        for t in sig.index[-k:]:
            out[t] = out.get(t, 0.0) + 1.0 / k
        return out

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        positions = pd.Series(np.arange(len(prices)), index=prices.index)
        month_last = positions.groupby(prices.index.to_period("M")).last().to_numpy()
        ends = month_last[-HOLD_MONTHS:][::-1]

        total: dict[str, float] = {}
        count = 0
        for p in ends:
            cohort = self._cohort(prices, int(p))
            if cohort is None:
                continue
            count += 1
            for t, w in cohort.items():
                total[t] = total.get(t, 0.0) + w
        if count == 0:
            return {}

        result = {t: float(w / count) for t, w in total.items() if w != 0.0}
        gross = sum(abs(w) for w in result.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            result = {t: float(w * scale) for t, w in result.items()}
        return result
