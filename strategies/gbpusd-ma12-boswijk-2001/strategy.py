"""Pound-dollar 1/2-day moving-average rule (dollars or flat).

Paper: Boswijk, H. P., Griffioen, G. A. W. and Hommes, C. H. (2001), "Success
and failure of technical trading strategies in the cocoa futures market",
Tinbergen Institute Discussion Paper. http://papers.tinbergen.nl/01016.pdf

Rules (meta.json "rules"):
1. Trade only the pound-dollar pair (GBP_USD), deciding once on every session of
   the currency calendar. The authors follow the pound value of one dollar, with
   the pound as the home currency and the dollar as the foreign currency.
2. Signal: compare the 1-day moving average of the rate (the latest close) with
   its 2-day moving average (the mean of the latest and the previous close), with
   no band, delay filter, fixed holding period or stop-loss. In pounds per
   dollar, a fast average above the slow one is a buy of dollars and below it is
   a sell. In GBP_USD quotes this means: latest close below the previous close =
   buy dollars; latest close above the previous close = sell dollars.
3. After a buy signal hold dollars against pounds: weight -1.0 in GBP_USD (100%
   of NAV).
4. After a sell signal exchange the dollars back into pounds, which is the
   authors' home currency and counts as no position: weight 0. The rule never
   bets on the pound against the dollar, so it is expected to be out of the
   market about half of the time.
5. If the two averages are equal (the rate is unchanged from the previous
   session), keep the existing position. Before the first signal, hold nothing.

Implementation notes
* The 1-day average is above or below the 2-day average exactly when the latest
  close is above or below the previous one, so only two closes are needed.
* Two closes count as unchanged within a relative tolerance of 1e-12.
* When the position already matches the signal, nothing is traded (None): the
  -1.0 weight is set when the short is opened and then drifts with the price.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIR = "GBP_USD"
DOLLAR_WEIGHT = -1.0
TIE_TOLERANCE = 1e-12


class Strategy(BaseStrategy):
    universe = ["GBP_USD"]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[PAIR].to_numpy()
        if len(closes) < 2:
            return None
        previous, latest = float(closes[-2]), float(closes[-1])
        if not (math.isfinite(previous) and math.isfinite(latest)):
            return None
        if math.isclose(latest, previous, rel_tol=TIE_TOLERANCE, abs_tol=0.0):
            return None

        held = ctx.holdings.get(PAIR, 0.0)
        if latest < previous:  # buy dollars: short GBP_USD
            return None if held < 0.0 else {PAIR: DOLLAR_WEIGHT}
        return None if held == 0.0 else {PAIR: 0.0}  # sell dollars: flat
