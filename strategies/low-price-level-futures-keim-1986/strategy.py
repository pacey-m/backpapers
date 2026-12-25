"""Low price level timing across futures.

Paper: Keim, D. B. and Stambaugh, R. F. (1986), "Predicting returns in the stock
and bond markets", Journal of Financial Economics 17, 357-390.
doi:10.1016/0304-405x(86)90070-x
(The application to commodity, currency and Treasury futures is an extension of
the paper's idea; see meta.json "replication".)

Rules (meta.json "rules"):
1. Decide on the last session of each month, using back-adjusted daily
   settlement prices of the twelve futures up to and including that day.
2. For each market, compute the simple average of its last 504 daily closes
   (about two years), including the decision day.
3. If the latest close is below that average, take a long position. If it is
   above the average, take a short position. If it equals the average, hold
   nothing.
4. Each market gets a notional weight of 1/12 of NAV (+1/12 long, -1/12 short),
   so gross exposure is at most 100% of NAV. There is no volatility scaling.
5. A market with fewer than 504 daily closes available gets zero weight. The
   other markets keep their 1/12 weights, with no redistribution.
6. Hold the positions until the next month-end, when all signals are recomputed
   and weights are reset.

Implementation notes
* "Daily closes available" are a column's non-NaN values. lookback is slightly
  longer than 504 so that an occasional missing value does not leave a market
  with too few closes; only the last 504 available closes are averaged.
* Every call returns all twelve target weights, so positions are reset to
  +/-1/12 at each month-end.
* The engine's one forced initial decision, before reporting starts, need not be
  a month-end; the same rule is applied to the closes known on that day.
* Futures contracts are large, so a small account cannot hold these exact
  weights.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 504
SLICE = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F",
        "NG=F",
        "GC=F",
        "HG=F",
        "ZC=F",
        "ZS=F",
        "ZW=F",
        "LE=F",
        "6E=F",
        "6J=F",
        "6A=F",
        "ZN=F",
    ]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            if len(closes) < WINDOW:
                targets[ticker] = 0.0
                continue
            window = closes.iloc[-WINDOW:]
            latest = float(window.iloc[-1])
            average = float(window.mean())
            if latest < average:
                targets[ticker] = SLICE
            elif latest > average:
                targets[ticker] = -SLICE
            else:
                targets[ticker] = 0.0
        return targets
