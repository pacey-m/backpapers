"""Crypto lottery (MAX) spread among coins held at a loss.

Paper: An, L., Wang, H., Wang, J. and Yu, J. (2020), "Lottery-Related Anomalies:
The Role of Reference-Dependent Preferences", Management Science.
doi:10.1287/mnsc.2018.3205 (the paper tests US stocks, not crypto).

Rules (meta.json "rules"):
1. At the close of the last day of each month, a coin is eligible if it has a
   price on that day, at least 10 daily returns in the month just ended, and at
   least 52 consecutive weekly prices for the reference price below. If fewer
   than 10 coins are eligible, hold nothing.
2. For each eligible coin, take weekly prices at 7-day steps back from the
   month-end date d: P(n) is the close 7n days before d, for n = 1 to T, where T
   is as many as are available up to 99. The reference price is the weighted
   average of P(1)..P(T), with weight V(1-V)^(n-1) on P(n), and the weights
   rescaled to sum to one. V = 0.016 for every coin and week.
3. Capital gains overhang: CGO = (P(1) - reference price) / P(1).
4. MAX is the coin's largest daily close-to-close return among the days of the
   calendar month just ended.
5. Rank the eligible coins by CGO and keep the lowest fifth. The group size is
   the number of eligible coins divided by 5, rounded to the nearest integer.
6. Within that lowest-CGO group only, rank by MAX. Take the lowest fifth and the
   highest fifth of the group, each of size max(1, group size / 5, rounded). Go
   long the low-MAX coins and short the high-MAX coins.
7. Weight the coins equally within each leg, long leg +50% of NAV and short leg
   -50%. All other coins have weight 0. Hold for one month, then form again.

Implementation notes
* The decision date d is the last row of the window and P(n) is the row 7n
  calendar days before it. P(1) is therefore one week before d.
* Gaps of up to 5 days are forward-filled for the weekly prices only. T counts
  the unbroken run of prices from P(1) backwards. The "price on d" test and the
  daily returns use unfilled prices.
* The first daily return of a month is measured from the previous month's last
  close.
* Group sizes are rounded half up. Ties in CGO or MAX are broken by ticker name.
* The engine's forced initial decision may not fall on a month-end. It is
  treated as d, and "the month just ended" is then that month up to d.
* lookback = 700 days covers P(99), which is 694 rows including d. The engine
  starts the backtest once every coin has that much history.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TURNOVER = 0.016
MAX_WEEKS = 99
MIN_WEEKS = 52
MIN_RETURNS = 10
MIN_ELIGIBLE = 10
MAX_GAP = 5
LEG_WEIGHT = 0.50


def fifth(count: int) -> int:
    """count / 5 rounded half up, using integer arithmetic."""
    return (count + 2) // 5


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD",
        "ADA-USD", "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD",
        "DASH-USD", "ETC-USD", "NEO-USD", "ZEC-USD", "DOGE-USD",
        "BNB-USD", "LINK-USD", "XEM-USD", "QTUM-USD", "DCR-USD",
        "BAT-USD", "ZRX-USD", "WAVES-USD", "LSK-USD", "VET-USD",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        n_weeks = min(MAX_WEEKS, (len(prices) - 1) // 7)
        if n_weeks < MIN_WEEKS:
            return target

        # Row n-1 of `weekly` is P(n), the close 7n days before d.
        rows = [len(prices) - 1 - 7 * n for n in range(1, n_weeks + 1)]
        weekly = prices.ffill(limit=MAX_GAP).iloc[rows]
        daily = prices / prices.shift(1) - 1.0
        in_month = daily.index.to_period("M") == prices.index[-1].to_period("M")
        month = daily.loc[in_month]
        decay = TURNOVER * (1.0 - TURNOVER) ** np.arange(n_weeks)

        cgo: dict[str, float] = {}
        max_return: dict[str, float] = {}
        for ticker in self.universe:
            if pd.isna(prices[ticker].iloc[-1]):
                continue
            returns = month[ticker].dropna()
            if len(returns) < MIN_RETURNS:
                continue
            values = weekly[ticker].to_numpy(dtype=float)
            missing = np.flatnonzero(np.isnan(values))
            weeks = int(missing[0]) if missing.size else len(values)
            if weeks < MIN_WEEKS:
                continue
            w = decay[:weeks]
            reference = float(np.dot(w, values[:weeks]) / w.sum())
            cgo[ticker] = float((values[0] - reference) / values[0])
            max_return[ticker] = float(returns.max())

        if len(cgo) < MIN_ELIGIBLE:
            return target

        group = sorted(cgo, key=lambda t: (cgo[t], t))[: fifth(len(cgo))]
        by_max = sorted(group, key=lambda t: (max_return[t], t))
        leg = max(1, fifth(len(group)))
        for ticker in by_max[:leg]:
            target[ticker] = LEG_WEIGHT / leg
        for ticker in by_max[-leg:]:
            target[ticker] = -LEG_WEIGHT / leg
        return target
