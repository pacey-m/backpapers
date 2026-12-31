"""Long-or-cash SMA timing with a 25% fixed fraction on non-equity futures.

Paper: Scholz, P. (2012), "Size matters! How position sizing determines risk and
return of technical timing strategies", CPQF Working Paper Series No. 31,
Frankfurt School of Finance & Management.
https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf

Rules (meta.json "rules"):
1. Capital is split into 16 equal budgets of 1/16 of NAV, one for each future:
   ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F,
   6E=F, 6J=F, 6B=F, 6A=F (our choice).
2. Every session, for each market, compute the 5-day simple moving average as the
   unweighted mean of the 5 daily closes before today (sessions t-5 to t-1;
   today's close is excluded).
3. If today's close is greater than or equal to that average, the market's signal
   is long; if it is below, the signal is cash. There are no short positions.
4. A long market gets a notional weight of 25% of its budget, that is
   0.25 / 16 = 1.5625% of NAV. A market in cash gets weight 0 and its budget is
   not moved to other markets, so gross exposure is at most 25% of NAV.
5. A position is opened or closed completely when the signal changes and is not
   otherwise adjusted: on a day when no market's signal changes, return no
   change. On a day when at least one signal changes, set every long market to
   1.5625% of NAV and every other market to 0 (our choice for the multi-market
   portfolio).
6. No stop-loss, volatility scaling or other filter is applied. Each market is
   expected to be in cash on roughly half of all days.

Implementation notes
* Each market uses its last 6 available closes: the latest one and the mean of
  the 5 before it. A market with fewer than 6 closes is in cash. A market with no
  price today therefore keeps its previous signal.
* A signal change is detected without state, by comparing today's signals with
  those computed from the window ending at the previous session.
* When nothing is held (including the first decision of the backtest), the full
  target weights are returned even if no signal changed. If every market is in
  cash, this trades nothing.
* Prices are back-adjusted; they are only compared with their own recent average.
* Futures contracts are large, so a small account cannot hold these exact weights.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = [
    "ZN=F", "ZB=F",
    "CL=F", "NG=F",
    "GC=F", "SI=F", "HG=F",
    "ZC=F", "ZS=F", "ZW=F",
    "LE=F", "HE=F",
    "6E=F", "6J=F", "6B=F", "6A=F",
]
SMA_DAYS = 5
FRACTION = 0.25
LONG_WEIGHT = FRACTION / len(MARKETS)


def _signals(prices: pd.DataFrame) -> dict[str, bool]:
    """True = long, False = cash, as of the last row of ``prices``."""
    signals: dict[str, bool] = {}
    for ticker in MARKETS:
        closes = prices[ticker].dropna()
        if len(closes) < SMA_DAYS + 1:
            signals[ticker] = False
            continue
        average = float(closes.iloc[-(SMA_DAYS + 1):-1].mean())
        signals[ticker] = bool(float(closes.iloc[-1]) >= average)
    return signals


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "D"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = _signals(prices)
        if ctx.holdings and today == _signals(prices.iloc[:-1]):
            return None
        return {t: (LONG_WEIGHT if today[t] else 0.0) for t in self.universe}
