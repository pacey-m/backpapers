"""Daylight switching between an Eastern European market and US equities.

Paper: Murgea, A. (2016), "Seasonal affective disorder and the Romanian stock
market", Economic Research-Ekonomska Istraživanja 29(1), 177-192.
doi:10.1080/1331677x.2016.1164924

Rules (meta.json "rules"):
1. On each session, classify the decision date by the direction of daylight at
   Romania's latitude: days are lengthening from 21 December to 20 June
   inclusive, and shortening from 21 June to 20 December inclusive (fixed
   calendar dates for the solstices are our choice). Only the direction is used,
   not the size of the daily change in daylight hours.
2. While days are shortening, hold 100% of NAV in EPOL (our proxy for the
   Romanian market) and nothing in SPY.
3. While days are lengthening, move the whole position out of the Romanian proxy
   into a market where returns rise with daylight: 100% of NAV in SPY (the choice
   of US equities is ours) and nothing in EPOL.
4. Reverse the switch each time the season changes again, and make no other
   trades in between. There is no January filter, lagged-return signal, stop or
   volatility scaling. The strategy is always fully invested in one of the two
   markets.

Implementation notes
* The season depends only on the decision date's month and day. The trade
  executes at the engine's usual lag, so the switch is filled after the first
  decision date of the new season.
* "No change" (None) is returned when the target ETF is held and the other is
  not, so the position drifts without being rebalanced. On the first decision
  nothing is held, so the position for the current season is entered.
* No price history is needed for the signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORTENING_START = (6, 21)  # (month, day), inclusive
SHORTENING_END = (12, 20)   # (month, day), inclusive
SHORTENING_TICKER = "EPOL"
LENGTHENING_TICKER = "SPY"


class Strategy(BaseStrategy):
    universe = ["EPOL", "SPY"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_day = (ctx.date.month, ctx.date.day)
        if SHORTENING_START <= month_day <= SHORTENING_END:
            target, other = SHORTENING_TICKER, LENGTHENING_TICKER
        else:
            target, other = LENGTHENING_TICKER, SHORTENING_TICKER

        if target in ctx.holdings and other not in ctx.holdings:
            return None
        return {target: 1.0, other: 0.0}
