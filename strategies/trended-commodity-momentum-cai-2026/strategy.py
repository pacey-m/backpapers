"""Trended commodity momentum with commodity ETFs.

Paper: Cai, C. X., Peng, L. and Keasey, K. (2026), "Trended Momentum",
Journal of Financial and Quantitative Analysis. doi:10.1017/s0022109026103275

Rules (meta.json "rules"):
1. Use daily adjusted closes. At each month-end t (the last session of the
   month), define the formation window as the sessions after the last session
   of month t-12 up to and including the last session of month t-1. This
   covers 11 months and skips the most recent month.
2. For each ETF, require at least 200 valid daily closes in the formation
   window; otherwise exclude it for this month.
3. Past return (PRET) = close on the last session of month t-1 divided by close
   on the last session of month t-12, minus 1.
4. Trend clarity (TC) = R^2 of an OLS regression of the daily adjusted close
   level on a time index 0, 1, ..., n-1 over the formation window (squared
   Pearson correlation between price and time).
5. Rank the eligible ETFs by TC. The high-clarity group is the top ceil(N/3)
   ETFs, where N is the number of eligible ETFs.
6. Within the high-clarity group, rank by PRET. Let k = floor(size of group / 2),
   with a minimum of 1 if the group has at least 2 members. The k highest-PRET
   ETFs are winners and the k lowest-PRET ETFs are losers. If the group has
   fewer than 2 members, this month's cohort is empty (all cash).
7. The cohort formed at month-end t gives each winner +0.5/k and each loser
   -0.5/k, so it is dollar-neutral with gross exposure 1.
8. Six-month holding period with overlapping cohorts: the target weights at
   month-end t are the sum of the cohorts formed at month-ends t, t-1, ..., t-5,
   each multiplied by 1/6. Each cohort's signal uses only data up to its own
   formation date. Offsetting positions in the same ETF net out.
9. Rebalance to these target weights at each month-end. Any unused capital
   stays in cash, which earns nothing. Gross exposure is at most 1.

Implementation notes
* Month-ends are the last available session of each calendar month in the
  window. The decision date's calendar month is month t; the engine's forced
  initial decision (not a month-end) is treated the same way, so its month
  t-1 is the previous calendar month.
* Past cohorts are rebuilt each call from the same window: the cohort formed in
  month q uses only closes up to the last session of month q-1 (and the
  month q-12 close), so it never sees data after its own formation date.
  A cohort whose month q-1 or q-12 close is not in the window is empty but
  still counts as 1/6, so exposure builds up gradually.
* R^2 uses the raw price level (not log) after dropping NaNs; zero price
  variance gives TC = 0. Ties in TC and PRET are broken by ticker order.
* lookback = 420 sessions covers the oldest cohort's formation window
  (month t-17 end through month t-6 end) with room to spare.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12      # month t-12 close is the start anchor
MIN_CLOSES = 200
HOLD_MONTHS = 6
COHORT_GROSS_SIDE = 0.5


def _r_squared(values: np.ndarray) -> float:
    n = len(values)
    if n < 2:
        return 0.0
    x = np.arange(n, dtype=float)
    y = values.astype(float)
    sy = float(np.std(y))
    sx = float(np.std(x))
    if sy <= 0.0 or sx <= 0.0:
        return 0.0
    corr = float(np.mean((x - x.mean()) * (y - y.mean()))) / (sx * sy)
    r2 = corr * corr
    return r2 if np.isfinite(r2) else 0.0


class Strategy(BaseStrategy):
    universe = ["GLD", "SLV", "PPLT", "PALL", "USO", "BNO", "UNG", "UGA",
                "DBA", "CORN", "WEAT", "SOYB", "CANE", "DBB", "CPER"]
    rebalance = "M"
    lookback = 420

    def _cohort(self, prices: pd.DataFrame, month_end: pd.Series,
                period: pd.Period) -> dict[str, float]:
        prev_p, start_p = period - 1, period - FORMATION_MONTHS
        if prev_p not in month_end.index or start_p not in month_end.index:
            return {}
        end_date, start_date = month_end[prev_p], month_end[start_p]
        window = prices.loc[(prices.index > start_date) & (prices.index <= end_date)]

        stats = []  # (ticker, tc, pret)
        for t in self.universe:
            if t not in prices.columns:
                continue
            series = window[t].dropna()
            if len(series) < MIN_CLOSES:
                continue
            p_end, p_start = prices.at[end_date, t], prices.at[start_date, t]
            if not (np.isfinite(p_end) and np.isfinite(p_start)) or p_start <= 0:
                continue
            pret = float(p_end / p_start - 1.0)
            stats.append((t, _r_squared(series.to_numpy()), pret))

        n = len(stats)
        group_size = (n + 2) // 3
        if group_size < 2:
            return {}
        order = {t: i for i, t in enumerate(self.universe)}
        by_tc = sorted(stats, key=lambda s: (-s[1], order[s[0]]))[:group_size]
        by_pret = sorted(by_tc, key=lambda s: (-s[2], order[s[0]]))
        k = max(1, group_size // 2)
        cohort: dict[str, float] = {}
        for s in by_pret[:k]:
            cohort[s[0]] = COHORT_GROSS_SIDE / k
        for s in by_pret[-k:]:
            cohort[s[0]] = -COHORT_GROSS_SIDE / k
        return cohort

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("M")
        month_end = pd.Series(prices.index, index=periods).groupby(level=0).max()
        current = periods[-1]

        total = {t: 0.0 for t in self.universe}
        for lag in range(HOLD_MONTHS):
            for t, w in self._cohort(prices, month_end, current - lag).items():
                total[t] += w / HOLD_MONTHS
        return {t: float(w) for t, w in total.items()}
