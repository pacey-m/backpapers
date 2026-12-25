"""Bid-ask spread premium, with the spread estimated from daily closes.

Paper: Amihud, Y. and Mendelson, H. (1986), "Asset pricing and the bid-ask
spread", Journal of Financial Economics 17(2), 223-249.
doi:10.1016/0304-405x(86)90065-6
The spread estimate follows Roll's (1984) serial-covariance formula.

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using only closes up to and
   including that day.
2. Eligible stocks are the S&P 500 members on the decision date that have a
   closing price on each of the last 253 sessions, which gives 252 daily simple
   returns.
3. On each of those 252 sessions, compute the equal-weighted average return of
   all eligible stocks and subtract it from each stock's return to get its
   market-adjusted return.
4. For each stock, compute the sample covariance c between its market-adjusted
   return on day t and on day t-1, using the 251 consecutive pairs in the window,
   each of the two series demeaned by its own average.
5. Estimate the spread with Roll's formula in signed form: s = 2*sqrt(-c) if c
   is negative, and s = -2*sqrt(c) if c is zero or positive. A higher s means a
   wider estimated spread.
6. Rank eligible stocks by s, breaking ties by ticker in alphabetical order. Let
   n be the number of eligible stocks divided by five, rounded down.
7. Buy the n stocks with the highest s in equal weights totalling +50% of NAV,
   and short the n stocks with the lowest s in equal weights totalling -50% of
   NAV.
8. All other stocks get zero weight. Positions are reset to these weights at
   every month-end. If fewer than 50 stocks are eligible, hold no positions.

Implementation notes
* The sample covariance divides by the number of pairs minus one (250).
* There is one ranking, from highest to lowest s, with tied stocks in
  alphabetical order. The longs are its first n names and the shorts its last n.
* Returns are computed only for stocks with all 253 closes, so nothing is
  forward filled.
* The engine's forced initial decision is not a month-end; the same rules are
  applied to the closes available on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CLOSES = 253
MIN_ELIGIBLE = 50
BUCKETS = 5
SIDE_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < CLOSES:
            return {}
        window = prices.iloc[-CLOSES:].dropna(axis=1, how="any")
        eligible = window.shape[1]
        if eligible < MIN_ELIGIBLE:
            return {}

        closes = window.to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        adjusted = returns - returns.mean(axis=1, keepdims=True)

        today = adjusted[1:]
        previous = adjusted[:-1]
        products = (today - today.mean(axis=0)) * (previous - previous.mean(axis=0))
        cov = products.sum(axis=0) / (len(today) - 1)
        # 2*sqrt(-c) for c < 0 and -2*sqrt(c) otherwise.
        spread = -2.0 * np.sign(cov) * np.sqrt(np.abs(cov))

        ranked = (
            pd.Series(spread, index=window.columns)
            .sort_index()
            .sort_values(ascending=False, kind="stable")
        )
        n = eligible // BUCKETS
        weight = SIDE_WEIGHT / n

        targets = {ticker: weight for ticker in ranked.index[:n]}
        targets.update({ticker: -weight for ticker in ranked.index[-n:]})
        return targets
