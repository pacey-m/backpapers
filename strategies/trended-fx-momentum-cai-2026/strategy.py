"""Trended G10 currency momentum (high trend-clarity winners minus losers).

Paper: Cai, C. X., Peng, L. and Keasey, K. (2026), "Trended Momentum",
Journal of Financial and Quantitative Analysis. doi:10.1017/s0022109026103275

Rules (meta.json "rules"):
1. Universe: nine G10 currencies against USD (EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK).
2. Currency value series: for each currency, build its daily value in USD. For
   EUR_USD, GBP_USD, AUD_USD and NZD_USD this is the pair price. For USD_JPY,
   USD_CHF, USD_CAD, USD_NOK and USD_SEK it is 1 / pair price.
3. Month-ends: a month-end is the last available session of each calendar month
   in the price history. The current decision date is month-end t.
4. Formation return (PRET): value at month-end t-1 divided by value at
   month-end t-12, minus 1 (an 11-month return skipping the most recent month).
5. Trend clarity (TC): take all daily values from the session after month-end
   t-12 through month-end t-1 inclusive. Regress the value on a time index
   0, 1, 2, ... by OLS with an intercept. TC is the R^2 of that fit. Require at
   least 150 valid daily observations; otherwise the currency is excluded.
6. Cohort formation at month-end t: rank the valid currencies by TC and take the
   top third (floor(n/3), at least 2). Within this high-TC group, the highest
   PRET is the winner and the lowest PRET the loser. Middle currencies get no
   position.
7. Cohort weights: long the winner at +0.5 and short the loser at -0.5, both
   against USD.
8. Overlapping holding: target = sum of cohorts formed at month-ends t, t-1,
   ..., t-5, each multiplied by 1/6, all recomputed from the price history on
   each decision date. Before six cohorts exist, use those that exist, each
   still weighted 1/6.
9. A weight w on a currency maps to +w on its XXX_USD pair or -w on its USD_XXX
   pair; weights on the same pair are summed.
10. Total gross exposure is at most 1.

Implementation notes
* Month-ends are the last row of each calendar month in the window; the
  decision date (last row) is month-end t. The engine's forced first decision is
  not a true month-end; its last row stands in for month-end t there.
* A cohort formed at month-end t-k uses only data up to month-end t-k-1 and
  needs month-end t-k-12 in the window; otherwise it is skipped.
* R^2 = corr(time, value)^2 with NaNs dropped; a constant series gets R^2 = 0.
* Ties (TC or PRET) are broken by the order of the pairs in the universe.
* If fewer than 2 currencies are valid, the cohort is empty.
* lookback = 430 weekdays (about 19.8 months) holds the 18 month-ends
  (t-17 .. t) the oldest cohort needs.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
         "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
FORMATION_MONTHS = 12
HOLD_MONTHS = 6
MIN_OBS = 150
LEG = 0.5


def _r_squared(y: np.ndarray) -> float:
    x = np.arange(len(y), dtype=float)
    mask = np.isfinite(y)
    x, y = x[mask], y[mask]
    if len(y) < 2:
        return 0.0
    dx = x - x.mean()
    dy = y - y.mean()
    sxx = float((dx * dx).sum())
    syy = float((dy * dy).sum())
    if sxx <= 0.0 or syy <= 0.0:
        return 0.0
    sxy = float((dx * dy).sum())
    return sxy * sxy / (sxx * syy)


class Strategy(BaseStrategy):
    universe = PAIRS
    rebalance = "M"
    lookback = 430

    def _cohort(self, values: pd.DataFrame, me_pos: list[int], f: int) -> dict[str, float]:
        """Currency weights of the cohort formed at month-end index f."""
        start = me_pos[f - FORMATION_MONTHS]
        end = me_pos[f - 1]
        stats = []
        for order, pair in enumerate(PAIRS):
            v0 = float(values[pair].iloc[start])
            v1 = float(values[pair].iloc[end])
            window = values[pair].iloc[start + 1:end + 1].to_numpy(dtype=float)
            n_obs = int(np.isfinite(window).sum())
            if n_obs < MIN_OBS or not (math.isfinite(v0) and math.isfinite(v1)) or v0 <= 0.0:
                continue
            pret = v1 / v0 - 1.0
            stats.append((pair, _r_squared(window), pret, order))
        n = len(stats)
        if n < 2:
            return {}
        size = max(n // 3, 2)
        high_tc = sorted(stats, key=lambda s: (-s[1], s[3]))[:size]
        ranked = sorted(high_tc, key=lambda s: (-s[2], s[3]))
        return {ranked[0][0]: LEG, ranked[-1][0]: -LEG}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        values = pd.DataFrame(
            {p: (prices[p] if p.endswith("_USD") else 1.0 / prices[p]) for p in PAIRS}
        )
        months = prices.index.to_period("M")
        last_dates = prices.index.to_series().groupby(months).max()
        me_pos = sorted(int(prices.index.get_loc(d)) for d in last_dates)

        currency_w = {p: 0.0 for p in PAIRS}
        last = len(me_pos) - 1
        for k in range(HOLD_MONTHS):
            f = last - k
            if f - FORMATION_MONTHS < 0:
                continue
            for pair, w in self._cohort(values, me_pos, f).items():
                currency_w[pair] += w / HOLD_MONTHS

        out = {}
        for pair in PAIRS:
            w = currency_w[pair]
            out[pair] = float(w if pair.endswith("_USD") else -w)
        return out
