"""Concentration-aware factor long-short without the Magnificent Seven.

Paper: Jiao, Z. (2026), "Factor Investing in the Age of the Magnificent Seven",
The Journal of Portfolio Management. doi:10.3905/jpm.2026.091

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date.
2. Remove the Magnificent Seven from the candidates, so their weight is always
   zero: AAPL, MSFT, AMZN, GOOGL, GOOG, META (also under its old ticker FB),
   NVDA and TSLA.
3. A remaining stock is eligible only if it has a valid close on each of the
   last 253 sessions, including the decision date.
4. Momentum score: the close 21 sessions before the decision date divided by the
   close 252 sessions before it, minus 1.
5. Volatility: the standard deviation of the last 252 daily simple returns up to
   and including the decision date.
6. Among eligible stocks, convert momentum to a percentile rank where higher
   momentum ranks higher, and volatility to a percentile rank where lower
   volatility ranks higher. The composite score is the simple average of the two
   ranks.
7. Let N be the number of eligible stocks and K = floor(N / 5). Buy the K stocks
   with the highest composite score in equal weights totalling +50% of NAV.
8. Short the K stocks with the lowest composite score in equal weights totalling
   -50% of NAV.
9. All other stocks have zero weight. Positions are reset to these targets every
   month. If there are fewer than 50 eligible stocks, hold nothing.

Implementation notes
* The columns of ``prices`` are the index members on the decision date. The
  excluded tickers are dropped by name; absent ones are ignored.
* Missing prices are not forward-filled.
* Stocks are ordered by composite score (highest first), with ties broken by
  ticker name (A to Z). Longs are the first K of that order and shorts the last
  K, so the two legs never overlap. The score is rounded to 12 decimals so that
  floating-point noise does not decide between equal ranks.
* The engine's one forced initial decision, before OOS_START, is not a
  month-end; the same calculation is applied to the data up to that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

EXCLUDED = ["AAPL", "MSFT", "AMZN", "GOOGL", "GOOG", "META", "FB", "NVDA", "TSLA"]
WINDOW = 253        # closes needed for 252 daily returns
SKIP = 21           # sessions skipped at the recent end of the momentum window
QUANTILE = 5        # K = floor(N / 5)
LEG = 0.50          # gross weight of each leg
MIN_ELIGIBLE = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}

        window = prices.iloc[-WINDOW:].drop(columns=EXCLUDED, errors="ignore")
        window = window.loc[:, window.notna().all()]
        count = window.shape[1]
        if count < MIN_ELIGIBLE:
            return {}

        momentum = window.iloc[-1 - SKIP] / window.iloc[0] - 1.0
        volatility = window.pct_change().iloc[1:].std()

        momentum_rank = momentum.rank(pct=True, ascending=True)
        low_vol_rank = volatility.rank(pct=True, ascending=False)
        composite = ((momentum_rank + low_vol_rank) / 2.0).round(12)

        # Highest score first; the stable sort keeps ties in ticker order.
        ordered = (-composite.sort_index()).sort_values(kind="stable").index
        k = count // QUANTILE

        target = {ticker: LEG / k for ticker in ordered[:k]}
        target.update({ticker: -LEG / k for ticker in ordered[-k:]})
        return target
