"""Bollinger band fade across ten futures markets.

Paper: Kolková, A. and Lenertová, L. (2016), "Binary Options As A Modern
Fenomenon Of Financial Business", International Journal of Entrepreneurial
Knowledge 4(1). doi:10.37335/ijek.v4i1.37

Rules (meta.json "rules"):
1. Decide at every session close, separately for each of the ten futures. Use
   the back-adjusted front-contract daily closes of that market.
2. For a session s, compute the simple moving average and the population
   standard deviation (ddof = 0) of the last 20 closes up to and including s.
3. Session s gives a long signal (+1) if its close is strictly below the average
   minus 2 standard deviations. It gives a short signal (-1) if its close is
   strictly above the average plus 2 standard deviations. Otherwise it gives no
   signal.
4. On decision date t, look at the signals of sessions t, t-1 and t-2. The
   market's direction is that of the most recent signal among these three, or
   flat if none of them has a signal.
5. A position is therefore held for 3 sessions after its latest signal. A new
   signal in the same direction restarts the 3-session count, and an opposite
   signal reverses the position at once. There is no exit at the middle band and
   no stop-loss.
6. Each long market gets a notional weight of +0.20 of NAV, each short market
   -0.20, and each flat market 0. Weights are not rescaled by the number of
   active markets, so gross exposure ranges from 0 to 2.0.
7. A market with fewer than 20 available closes for a session gives no signal
   for that session. Positions are expected to be flat in any given market most
   of the time.

Implementation notes
* The rule is stateless: the signals of the last three sessions are rebuilt from
  the price history on every call, so no entry dates are needed.
* The full weight vector is returned on every decision date (never "no change"),
  so open positions are brought back to 0.20 of NAV each session.
* Sessions t, t-1 and t-2 are the last three rows of ``prices``. Missing closes
  are dropped market by market before taking the last 20; a session with no
  close for a market gives that market no signal.
* A window of identical closes (zero standard deviation) gives no signal.
* lookback = 40 sessions covers the 22 needed, with room for missing closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20
BAND_STDS = 2.0
SIGNAL_SESSIONS = 3
SLICE = 0.20


def _signal(closes: pd.Series) -> int:
    """+1, -1 or 0 for the session of the last close in ``closes``."""
    window = closes.to_numpy(dtype=float)[-WINDOW:]
    if len(window) < WINDOW or np.ptp(window) == 0.0:
        return 0
    mean = window.mean()
    band = BAND_STDS * window.std(ddof=0)
    if window[-1] < mean - band:
        return 1
    if window[-1] > mean + band:
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "ZN=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "LE=F", "HE=F",
    ]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        newest_first = prices.index[-SIGNAL_SESSIONS:][::-1]
        target: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            direction = 0
            for session in newest_first:
                if session not in closes.index:
                    continue
                direction = _signal(closes.loc[:session])
                if direction != 0:
                    break
            target[ticker] = SLICE * direction
        return target
