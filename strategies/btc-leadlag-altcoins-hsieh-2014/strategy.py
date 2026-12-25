"""Bitcoin leads the altcoins: weekly lead-lag.

Paper: Hsieh, H.-C. (2014), "The causal relationships between stock returns,
trading volume, and volatility: Empirical evidence from Asian listed real estate
companies", International Journal of Managerial Finance.
doi:10.1108/ijmf-10-2013-0103

Rules (meta.json "rules"):
1. Decide once a week, at the close of the last UTC day of each week, using daily
   closes up to and including that day.
2. Signal: Bitcoin's 7-day return, equal to the BTC-USD close on the decision day
   divided by the BTC-USD close 7 calendar days (7 daily sessions) earlier,
   minus 1.
3. If the signal is positive, hold a long position of +25% of NAV in each of
   ETH-USD, LTC-USD, XRP-USD and BCH-USD.
4. If the signal is negative, hold a short position of -25% of NAV in each of the
   same four coins.
5. If the signal is exactly zero, or cannot be computed because a Bitcoin price
   is missing, hold no position.
6. If one of the four coins has no price on the decision day, give it zero weight
   and split the 100% gross exposure equally among the coins that do have a
   price, in the direction of the signal.
7. BTC-USD is never traded: its weight is always 0.
8. Weights are reset to these targets every week, also when the signal has not
   changed. Gross exposure is 100% of NAV, and the basket is expected to be short
   in a large share of weeks, roughly 40-50%.

Implementation notes
* The crypto calendar has one row per UTC day, so the close 7 days earlier is the
  8th row from the end and lookback = 8. A missing BTC-USD close at either end is
  not forward-filled.
* Target weights are returned on every decision date (never "no change"),
  including the engine's forced initial decision.
* Trades execute with the engine's usual delay after the decision date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEADER = "BTC-USD"
FOLLOWERS = ["ETH-USD", "LTC-USD", "XRP-USD", "BCH-USD"]
SIGNAL_DAYS = 7
GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "BCH-USD"]
    rebalance = "W"
    lookback = SIGNAL_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        leader = prices[LEADER]
        if len(leader) <= SIGNAL_DAYS:
            return target

        now = float(leader.iloc[-1])
        past = float(leader.iloc[-1 - SIGNAL_DAYS])
        if not (math.isfinite(now) and math.isfinite(past) and past > 0.0):
            return target

        signal = now / past - 1.0
        if signal == 0.0:
            return target

        priced = [t for t in FOLLOWERS if math.isfinite(float(prices[t].iloc[-1]))]
        if not priced:
            return target

        weight = math.copysign(GROSS / len(priced), signal)
        for ticker in priced:
            target[ticker] = weight
        return target
