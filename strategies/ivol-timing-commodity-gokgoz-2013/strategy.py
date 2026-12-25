"""Idiosyncratic volatility timing in commodity futures.

Paper: Gökgöz, F. and Altıntaş, İ. (2013), "Does Idiosyncratic Volatility Matter
in the Emerging Markets? Istanbul Stock Exchange Evidence", Economic
Research-Ekonomska Istraživanja. doi:10.1080/1331677x.2013.11517626
(The commodity futures application and the trading rule are our own
construction; see meta.json "replication".)

Rules (meta.json "rules"):
1. Universe: the 12 futures CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F,
   LE=F, HE=F, KT=F and YO=F. Decisions are made at the close of the last
   session of each month.
2. Compute each future's daily simple return from its back-adjusted close. On
   each day, the commodity market return is the equal-weighted average of the
   returns of the futures that have a return that day.
3. Each future's idiosyncratic daily return is its return minus that day's
   market return.
4. For each future and each calendar month, sum the squared idiosyncratic daily
   returns over the sessions of the month. This is its monthly idiosyncratic
   variance. A future needs at least 15 daily returns in the month to be
   included for that month.
5. The aggregate idiosyncratic variance of a month is the equal-weighted average
   of the monthly idiosyncratic variances of the included futures.
6. At each month-end, compare the current month's aggregate value with the
   median of the last 24 monthly values, including the current one. All 24
   months must be available; until then hold no position.
7. If the current value is above the median, go long the basket: each of the N
   futures with a valid price and current-month value gets a weight of +1/N of
   NAV (gross exposure 100%).
8. If the current value is below the median, go short the basket: each of those
   futures gets a weight of -1/N.
9. If the current value equals the median, hold no position. Weights are reset
   to these targets at every month-end. The strategy is expected to be long about
   half the time and short about half the time.

Implementation notes
* A missing price gives a missing return, and the next return is measured from
  the last valid close. A zero or negative back-adjusted price makes both the
  return into it and the return out of it missing.
* The first calendar month of the price window may be partial, so it is dropped
  before the last 24 monthly values are taken. lookback = 700 sessions holds
  more than 24 full months.
* A "valid price" is a positive close on the decision date.
* The engine's one forced initial decision is not a month-end; there the
  month to date stands in for the current month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MEDIAN_MONTHS = 24
MIN_RETURNS = 15


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F",
        "ZS=F", "ZW=F", "LE=F", "HE=F", "KT=F", "YO=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        previous = prices.ffill().shift(1)
        returns = (prices / previous - 1.0).where((prices > 0) & (previous > 0))

        market = returns.mean(axis=1)
        squared = returns.sub(market, axis=0) ** 2

        month = prices.index.to_period("M")
        counts = returns.groupby(month).count()
        variance = squared.groupby(month).sum().where(counts >= MIN_RETURNS)

        aggregate = variance.mean(axis=1).iloc[1:].iloc[-MEDIAN_MONTHS:]
        if len(aggregate) < MEDIAN_MONTHS or aggregate.isna().any():
            return {}

        current = float(aggregate.iloc[-1])
        median = float(aggregate.median())
        if current > median:
            direction = 1.0
        elif current < median:
            direction = -1.0
        else:
            return {}

        close = prices.iloc[-1]
        latest = variance.iloc[-1]
        basket = [
            t for t in self.universe
            if close[t] > 0 and pd.notna(latest[t])
        ]
        if not basket:
            return {}
        return {t: direction / len(basket) for t in basket}
