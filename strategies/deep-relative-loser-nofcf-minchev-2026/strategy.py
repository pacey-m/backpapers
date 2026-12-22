"""Deep relative losers vs SPY (price leg of the Cash Flow Recovery strategy).

Paper: Minchev, T. (2026), "The Cash Flow Recovery Strategy: Exploiting
Investment Asymmetry Through Deep Relative Price Dislocations and Positive Free
Cash Flow", Zenodo. doi:10.5281/zenodo.25447973

Rules (meta.json "rules"):
1. On the last session of each month, take the current S&P 500 members and SPY.
2. For each stock, compute its trailing 252-session total (adjusted) return and
   SPY's trailing 252-session return.
3. The relative return is the stock's return minus SPY's return. A stock
   qualifies if its relative return is -0.40 or lower. Skip stocks with missing
   prices in the window.
4. Rank the qualifying stocks by relative return, from most negative upward,
   and select the 20 lowest. If fewer than 20 qualify, select all of them.
5. Give each selected stock a weight of 5% of NAV. Any unfilled slots stay in
   cash, so the sum of weights is at most 1.
6. Hold the portfolio until the next month-end and recompute. Short nothing,
   and give SPY weight 0 at all times.
7. Expect to be mostly invested after market declines and partly in cash in
   strong bull markets, when few stocks qualify.

Implementation notes
* The 252-session return uses the last 253 adjusted closes in the window:
  close[t] / close[t-252] - 1. A stock with any NaN (or a non-positive starting
  price) in those 253 rows is skipped.
* Ties in relative return are broken by ticker, so the selection is
  deterministic.
* If no stock qualifies (or SPY's return cannot be computed), the portfolio is
  all cash. Stocks not selected are given weight 0 by omission; SPY is always 0.
* The engine's forced first decision is not a month-end; the rule is applied
  to the latest close as if it were one.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

BENCHMARK = "SPY"
WINDOW = 252
THRESHOLD = -0.40
MAX_NAMES = 20
WEIGHT = 0.05


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {BENCHMARK: 0.0}
        if len(prices) < WINDOW + 1 or BENCHMARK not in prices.columns:
            return out

        window = prices.iloc[-(WINDOW + 1):]
        first = window.iloc[0]
        last = window.iloc[-1]

        spy_first = float(first[BENCHMARK])
        spy_last = float(last[BENCHMARK])
        if not (math.isfinite(spy_first) and math.isfinite(spy_last)) or spy_first <= 0.0:
            return out
        spy_ret = spy_last / spy_first - 1.0

        complete = window.notna().all()
        candidates = []
        for ticker in window.columns:
            if ticker == BENCHMARK or not bool(complete[ticker]):
                continue
            p0 = float(first[ticker])
            p1 = float(last[ticker])
            if p0 <= 0.0 or not (math.isfinite(p0) and math.isfinite(p1)):
                continue
            rel = (p1 / p0 - 1.0) - spy_ret
            if math.isfinite(rel) and rel <= THRESHOLD:
                candidates.append((rel, str(ticker)))

        candidates.sort()
        for _, ticker in candidates[:MAX_NAMES]:
            out[ticker] = WEIGHT
        return out
