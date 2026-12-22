"""Dispersion-gated cross-sectional momentum.

Paper: Stivers, C. T. and Sun, L. (2010), "Cross-Sectional Return Dispersion
and Time Variation in Value and Momentum Premiums", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109010000384

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. Use adjusted daily
   closes and compute daily simple returns.
2. Each day t, compute daily RD(t) as the cross-sectional standard deviation of
   that day's simple returns across stocks with valid returns on that day.
3. Define the monthly dispersion measure as the mean of RD over the last 21
   sessions. Compute it for each of the last 250 sessions, so each day uses the
   21 sessions ending that day.
4. At each month-end, compare the current 21-day mean RD with the median of
   those 250 daily values (the trailing one-year median). 'Low RD' means
   current < median.
5. If RD is low: compute 12-1 momentum for each stock as
   close(t-21)/close(t-252)-1, requiring a full history. Rank stocks, go long
   the top decile equally weighted with a total weight of +0.5, and short the
   bottom decile equally weighted with a total weight of -0.5.
6. If RD is high (current >= median): hold no positions (all weights 0, cash).
7. Rebalance monthly at the last session of the month; trades execute at the
   next close.

Implementation notes
* RD is computed over the columns present in the window (the decision date's
  members), using every stock with a non-NaN return on each day; the standard
  deviation uses pandas' default sample estimator (ddof=1). A day with fewer
  than two valid returns gives NaN RD.
* 250 values of a 21-day mean need 270 returns, i.e. 271 closes; the momentum
  signal needs 253 closes (t-252 .. t). With fewer than 271 rows, or if any of
  the 250 dispersion values is NaN, the strategy holds nothing.
* The median of the 250 values includes the current value.
* "Full history" (simplest reading): a stock needs a valid, positive close on
  every one of the last 253 sessions; others are excluded from the ranking.
* Decile size is floor(N / 10) stocks per leg (at least 1); ties are broken by
  ticker so the result is deterministic.
* The forced first decision (not a month-end) applies the same rules.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RD_WINDOW = 21
MEDIAN_WINDOW = 250
SKIP = 21
MOM_WINDOW = 252
LEG_WEIGHT = 0.5
MIN_ROWS = RD_WINDOW + MEDIAN_WINDOW  # 271 closes


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_ROWS:
            return {}

        # Daily cross-sectional dispersion and its 21-day mean.
        returns = prices.pct_change(fill_method=None)
        rd = returns.std(axis=1, ddof=1)
        rd_mean = rd.rolling(RD_WINDOW, min_periods=RD_WINDOW).mean()
        recent = rd_mean.iloc[-MEDIAN_WINDOW:]
        if len(recent) < MEDIAN_WINDOW or recent.isna().any():
            return {}
        current = float(recent.iloc[-1])
        median = float(recent.median())
        if not current < median:
            return {}

        # 12-1 momentum on stocks with a full 253-session history.
        window = prices.iloc[-(MOM_WINDOW + 1):]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] == 0:
            return {}
        mom = window.iloc[-1 - SKIP] / window.iloc[0] - 1.0
        mom = mom[mom.notna() & (mom.abs() != float("inf"))]

        n = len(mom) // 10
        if n < 1:
            return {}
        ranked = pd.DataFrame({"ticker": mom.index.astype(str), "mom": mom.to_numpy()})
        ranked = ranked.sort_values(["mom", "ticker"], ascending=[True, True], kind="mergesort")
        shorts = list(ranked["ticker"].iloc[:n])
        longs = list(ranked["ticker"].iloc[-n:])

        out: dict[str, float] = {}
        for t in shorts:
            out[t] = -LEG_WEIGHT / n
        for t in longs:
            out[t] = LEG_WEIGHT / n
        return {t: float(w) for t, w in out.items()}
