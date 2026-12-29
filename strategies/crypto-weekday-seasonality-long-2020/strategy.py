"""Cross-sectional same-weekday seasonality in cryptocurrencies.

Paper: Long, H., Zaremba, A., Demir, E., Szczygielski, J. J. and Vasenin, M.
(2020), "Seasonality in the Cross-Section of Cryptocurrency Returns", Finance
Research Letters 35, 101566. doi:10.1016/j.frl.2020.101566

Rules (meta.json "rules"):
1. Universe: the listed USD cryptocurrency pairs, using daily closes on the 24/7
   calendar (one session per UTC day).
2. Rebalance every day. A decision taken at the close of day d is filled at the
   close of day d+1 and so earns the return of day d+2. Call d+2 the target day
   t, and rank coins for the weekday of t.
3. For each coin, compute SEAS as the simple average of its 20 daily log returns
   ln(P(s)/P(s-1)) on the days s = t-7, t-14, ..., t-140 (that is, d-5, d-12,
   ..., d-138).
4. A coin is eligible on day d if all 20 of those returns can be computed (our
   choice), it has a close on day d (our choice), and that close is above 0.005
   USD. If fewer than 20 coins are eligible, hold no positions.
5. Sort the eligible coins by SEAS into quintiles. Each extreme quintile holds
   floor(N/5) of the N eligible coins (our choice for the rounding), with ties
   broken by ticker name (our choice).
6. Hold the highest-SEAS quintile long with equal weights summing to +100% of
   NAV and the lowest-SEAS quintile short with equal weights summing to -100% of
   NAV. All other coins get zero weight. Reset the target weights every day.

Implementation notes
* The crypto calendar has one row per day with no gaps, so days are counted by
  position: the last row is day d, and s = d-(7k-2) for k = 1..20.
* The oldest return (s = d-138) also needs the close of d-139, so 140 rows are
  required.
* Missing prices are not forward-filled: a coin missing any price needed for
  its 20 returns is not eligible.
* Ties: coins are sorted ascending by (SEAS, ticker); the first floor(N/5) are
  the short quintile and the last floor(N/5) the long quintile.
* Gross exposure is exactly 200% by rule. Each weight is rounded down at the
  12th decimal so that floating-point summation cannot exceed 2.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WEEKS = 20
DAYS_PER_WEEK = 7
TARGET_LEAD = 2            # the target day t is d + 2
MIN_PRICE = 0.005
MIN_ELIGIBLE = 20
QUANTILES = 5
ROUNDING = 1e12
ROWS_NEEDED = DAYS_PER_WEEK * WEEKS  # d-139 .. d


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "BCH-USD", "LTC-USD", "EOS-USD",
        "BNB-USD", "XLM-USD", "ADA-USD", "TRX-USD", "XMR-USD", "DASH-USD",
        "ETC-USD", "NEO-USD", "XEM-USD", "ZEC-USD", "XTZ-USD", "DOGE-USD",
        "LINK-USD", "BAT-USD", "DCR-USD", "QTUM-USD", "BTG-USD", "OMG-USD",
        "ZRX-USD", "LSK-USD", "WAVES-USD", "ICX-USD", "BTS-USD", "SC-USD",
        "DGB-USD", "REP-USD", "KNC-USD", "STEEM-USD", "XVG-USD", "KMD-USD",
        "MANA-USD", "SNT-USD",
    ]
    rebalance = "D"
    lookback = ROWS_NEEDED

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        if len(prices) < ROWS_NEEDED:
            return target

        positive = prices.where(prices > 0.0)
        log_returns = np.log(positive / positive.shift(1))
        last = len(prices) - 1
        signal_rows = [
            last - (DAYS_PER_WEEK * k - TARGET_LEAD) for k in range(1, WEEKS + 1)
        ]
        seas = log_returns.iloc[signal_rows].mean(skipna=False)
        close = prices.iloc[-1]

        eligible = [
            t for t in self.universe
            if math.isfinite(seas[t]) and close[t] > MIN_PRICE
        ]
        if len(eligible) < MIN_ELIGIBLE:
            return target

        ranked = sorted(eligible, key=lambda t: (float(seas[t]), t))
        size = len(ranked) // QUANTILES
        weight = math.floor(ROUNDING / size) / ROUNDING
        for ticker in ranked[:size]:
            target[ticker] = -weight
        for ticker in ranked[-size:]:
            target[ticker] = weight
        return target
