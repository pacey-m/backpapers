"""Commodity term structure quintile long-short (6-month average roll yield).

Paper: Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity
Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility",
Journal of Futures Markets 35(3), 274-297. doi:10.1002/fut.21656

Rules (meta.json "rules"):
1. Universe: the 23 listed commodity futures, each as its front contract (the
   engine's =F series).
2. At each month-end, for every future compute the signal: the mean of its
   annualised roll yield (front vs next contract, positive = backwardation)
   over the past 6 months (about 126 sessions of daily values). If fewer than
   126 days of roll-yield history are available, use all available days; skip
   a future with no roll-yield data.
3. Rank the futures by this signal. Long quintile = the top 20% (round the
   count to the nearest integer, at least 3); short quintile = the bottom 20%
   (same count).
4. Weights: each long future gets +0.5/n and each short future gets -0.5/n
   (n = number of futures per side), so gross exposure is 1.0 and net is 0.
   Every other future gets 0.
5. Hold for a month, then re-rank at the next month-end. Trades execute at the
   next session's close as the engine does.

Implementation notes
* IMPORTANT: the engine supplies the roll yield only for the decision date
  (``ctx.carry``); its history is not in ``prices``, cannot be rebuilt from
  back-adjusted prices, and strategies may not keep state between calls. The
  only roll-yield day "available" is therefore the decision date itself, so by
  rule 2's fallback (and the extraction notes) the signal is the current
  annualised roll yield, not a true 6-month average. This is effectively an
  R = 1-day signal and will turn over more than the paper's R = 6 portfolio.
* Futures missing from ``ctx.carry`` or with a non-finite value are skipped.
* n = max(3, round-half-up(0.2 * N)) for N valid futures. If 2n would exceed N
  (fewer than 6 valid futures), n is cut to N // 2 so the two sides do not
  overlap; with fewer than 2 valid futures nothing is held. (The extraction
  note's "n = 2 when fewer than 10 markets" is not in the rules and is not
  applied: with 6-9 markets the rules' minimum of 3 per side holds.)
* Ties in the signal are broken by ticker name, so the ranking is deterministic.
* ``prices`` is not used by the signal; lookback is kept small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

QUINTILE = 0.20
MIN_PER_SIDE = 3
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signal: dict[str, float] = {}
        for t in self.universe:
            value = ctx.carry.get(t)
            if value is not None and math.isfinite(float(value)):
                signal[t] = float(value)

        count = len(signal)
        n = max(MIN_PER_SIDE, int(math.floor(QUINTILE * count + 0.5)))
        n = min(n, count // 2)
        if n < 1:
            return {t: 0.0 for t in self.universe}

        ranked = sorted(signal, key=lambda t: (-signal[t], t))
        longs = set(ranked[:n])
        shorts = set(ranked[-n:])

        out: dict[str, float] = {}
        for t in self.universe:
            if t in longs:
                out[t] = SIDE_GROSS / n
            elif t in shorts:
                out[t] = -SIDE_GROSS / n
            else:
                out[t] = 0.0
        return out
