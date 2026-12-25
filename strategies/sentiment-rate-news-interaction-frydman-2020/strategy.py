"""Sentiment-conditioned interest-rate news timing on SPY.

Paper: Frydman, R., Mangee, N. and Stillwagon, J. R. (2020), "How Market
Sentiment Drives Forecasts of Stock Returns", Journal of Behavioral Finance.
doi:10.1080/15427560.2020.1774769

Rules (meta.json "rules"):
1. Decide at each month-end close. The target weight applies from the next
   session's close, as the engine does.
2. Sentiment proxy: compute the ^VIX month-end close and its mean over the
   previous 6 months of month-end closes (the current one included). Optimism
   if VIX is below that mean, pessimism if it is above.
3. Rate-news proxy: compute the one-month change in ^TNX (the current month-end
   close minus the previous month-end close). Good news if the change is below
   0, bad news if it is above 0.
4. If optimism and good news hold: SPY weight +1.0.
5. If pessimism and bad news hold: SPY weight -1.0.
6. In all other cases (conflicting signals): SPY weight 0, held in cash.
7. Weights for ^VIX and ^TNX are always 0.
8. Expected to be in cash roughly half the time, and net short a meaningful
   share of the time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest "month-end" row. (The engine's forced
  initial decision is not a month-end; there the latest close stands in.)
* Following the extraction notes, if fewer than 7 month-ends are available the
  strategy holds cash. lookback = 200 sessions always holds more than 7.
* Ties (VIX exactly at its mean, or a zero yield change) are neither optimism/
  pessimism nor good/bad news, so they fall into "all other cases": cash.
* ^VIX and ^TNX are signals only and are never given weight.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SENTIMENT_MONTHS = 6
MIN_MONTH_ENDS = 7
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX", "^TNX"]
    rebalance = "M"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0, "^VIX": 0.0, "^TNX": 0.0}
        month_end = prices[["^VIX", "^TNX"]].groupby(prices.index.to_period("M")).last()
        month_end = month_end.dropna()
        if len(month_end) < MIN_MONTH_ENDS:
            return flat

        vix = month_end["^VIX"]
        vix_now = float(vix.iloc[-1])
        vix_mean = float(vix.iloc[-SENTIMENT_MONTHS:].mean())
        tnx_change = float(month_end["^TNX"].iloc[-1] - month_end["^TNX"].iloc[-2])
        if not all(math.isfinite(x) for x in (vix_now, vix_mean, tnx_change)):
            return flat

        optimism = vix_now < vix_mean
        pessimism = vix_now > vix_mean
        good_news = tnx_change < 0.0
        bad_news = tnx_change > 0.0

        spy = 0.0
        if optimism and good_news:
            spy = LONG_WEIGHT
        elif pessimism and bad_news:
            spy = SHORT_WEIGHT
        return {"SPY": spy, "^VIX": 0.0, "^TNX": 0.0}
