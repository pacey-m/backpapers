"""Volatility-adjusted 12-month momentum, long-short on the S&P 500.

Paper: Thakker, D. (2026), "Momentum in India, Part II: Volatility-Adjusted
Momentum", SSRN working paper. doi:10.2139/ssrn.7807058

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (month-end, last session of
   the month).
2. For each stock, compute the 12-month return as close[t-21] / close[t-252] - 1,
   skipping the most recent month.
3. Compute the standard deviation of daily simple returns over the same window,
   from t-252 to t-21 (231 daily returns).
4. Score = 12-month return divided by that daily standard deviation. Drop stocks
   with missing history in the window.
5. Rank stocks by score. Go long the top 10% of stocks, equally weighted, at a
   total weight of +1.0.
6. Go short the bottom 10% of stocks, equally weighted, at a total weight of
   -1.0. Gross exposure is 2.0 and the portfolio is dollar neutral.
7. Rebalance fully at each month-end. Trades execute at the next session's close.

Implementation notes
* t is the last row of ``prices``: close[t-21] is ``iloc[-22]`` and close[t-252]
  is ``iloc[-253]``, so the window is rows ``iloc[-253:-21]`` (232 closes, 231
  daily returns). lookback = 260 covers the 253 rows needed.
* A stock is eligible only if every close in that window is present and
  positive and its daily standard deviation is positive; all others are skipped.
* The standard deviation uses pandas' default sample estimator (ddof=1). Every
  stock has the same 231 returns, so the choice does not affect the ranking.
* Names per side: k = max(1, round(0.1 * N)) with N eligible stocks, rounding
  halves up (floor(0.1 * N + 0.5)). With fewer than 2 eligible stocks the
  portfolio is flat.
* Ties in score are broken by ticker (alphabetical) for determinism.
* The engine's forced first decision is not a month-end; the same rule is
  applied there to the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_DAYS = 252     # close[t-252]
SKIP_DAYS = 21      # close[t-21]
DECILE = 0.10
SIDE_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_DAYS + 1:
            return {}
        window = prices.iloc[-(LONG_DAYS + 1):-SKIP_DAYS]
        ok = window.notna().all() & (window > 0).all()
        window = window.loc[:, ok]
        if window.shape[1] < 2:
            return {}

        ret_12m = window.iloc[-1] / window.iloc[0] - 1.0
        daily_std = window.pct_change().iloc[1:].std()
        valid = daily_std.notna() & (daily_std > 0) & ret_12m.notna()
        score = (ret_12m[valid] / daily_std[valid]).sort_index()

        n = len(score)
        if n < 2:
            return {}
        k = max(1, int(math.floor(DECILE * n + 0.5)))
        k = min(k, n // 2)

        shorts = score.sort_values(ascending=True, kind="mergesort").index[:k]
        longs = score.sort_values(ascending=False, kind="mergesort").index[:k]

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = SIDE_WEIGHT / k
        for t in shorts:
            out[str(t)] = -SIDE_WEIGHT / k
        return out
