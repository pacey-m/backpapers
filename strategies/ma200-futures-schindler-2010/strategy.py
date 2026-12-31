"""200-day moving average long-or-out rule on futures.

Paper: Schindler, F., Rottke, N. B. and Füss, R. (2010), "Testing the
Predictability and Efficiency of Securitized Real Estate Markets", Journal of
Real Estate Portfolio Management. doi:10.1080/10835547.2010.12089867

Rules (meta.json "rules"):
1. Trade ten futures: ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F and
   6J=F. Each market is evaluated separately after every daily close.
2. For each market, compute the simple (arithmetic, equally weighted) average of
   its last 200 daily closes of the back-adjusted series, including today's close
   (including today is our choice).
3. If today's close is above the average, the market's state is long. If it is
   below, the state is out (flat, never short). A close exactly equal to the
   average keeps the previous state (our choice). The first state is set by where
   the close stands relative to the average, without waiting for a fresh
   crossing. Each market is expected to be out roughly 40% of the time (our
   estimate).
4. Each market has a fixed slice of one tenth of the portfolio (our choice): a
   long market gets a notional weight of +0.10 of NAV and a market that is out
   gets 0. The slice of a market that is out is not given to the others, so gross
   exposure is between 0 and 1.
5. Return new target weights only on the first decision and on days when at least
   one market's state changes; otherwise return no change. Orders from a signal
   are executed at the next session's close.

Implementation notes
* Missing values are dropped per market before taking the last 200 closes. A
  market with fewer than 200 valid closes is out.
* No state is kept between calls. A tie takes the state of the last earlier
  session in the window where the close differed from its own 200-day average;
  if there is none, the market is out.
* A change is found by comparing today's ten states with those of the previous
  session. With no positions held (which includes the first decision) the
  targets are always returned; if every market is out they are all zero, so
  nothing is traded.
* On a change day all ten targets are returned, so long markets are reset to 10%.
* lookback = 260 sessions: 200 for the average, plus earlier states for the
  previous session and for ties.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 200
SLICE = 0.10


def _states(closes: pd.Series) -> pd.Series:
    """State after each valid close: 1.0 = long, 0.0 = out."""
    valid = closes.dropna()
    average = valid.rolling(SMA_DAYS).mean()
    state = pd.Series(float("nan"), index=valid.index)
    state = state.mask(valid > average, 1.0).mask(valid < average, 0.0)
    # Ties keep the previous state; with no earlier state the market is out.
    return state.ffill().fillna(0.0)


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        states = pd.DataFrame({t: _states(prices[t]) for t in self.universe})
        states = states.reindex(prices.index).ffill().fillna(0.0)
        today = states.iloc[-1]
        previous = states.iloc[-2]

        if ctx.holdings and today.equals(previous):
            return None
        return {t: (SLICE if today[t] == 1.0 else 0.0) for t in self.universe}
