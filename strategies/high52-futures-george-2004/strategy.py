"""52-week high momentum across futures markets.

Paper: George, T. J. and Hwang, C.-Y. (2004), "The 52-Week High and Momentum
Investing", The Journal of Finance. doi:10.1111/j.1540-6261.2004.00695.x
(The paper studies US stocks; applying the signal to futures is an extension.)

Rules (meta.json "rules"):
1. Universe: the 24 futures CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, ZC=F,
   ZS=F, ZW=F, LE=F, HE=F, ZF=F, ZN=F, ZB=F, ES=F, NQ=F, YM=F, 6E=F, 6J=F,
   6B=F, 6A=F, 6C=F, 6S=F (front contract, back-adjusted).
2. Decide on the last session of each month, using only data up to and including
   that day. Trades execute at the next session's close.
3. A market is eligible if it has a close on the decision date (after carrying
   the last close forward over gaps of at most 5 sessions) and at least 252
   closes up to that date.
4. For each eligible market, compute nearness = latest back-adjusted close
   divided by the highest back-adjusted close over the last 252 sessions,
   including the decision date. The value is at most 1.
5. Rank eligible markets by nearness. With N eligible markets, let
   K = floor(N / 3). Go long the K markets with the highest nearness and short
   the K with the lowest. Break ties by ticker in alphabetical order (the
   earlier ticker ranks as nearer to its high). The remaining markets get zero
   weight.
6. For each selected market, compute volatility as the standard deviation of
   its daily simple returns over the last 60 sessions.
7. Within the long leg, set weights proportional to 1 / volatility and scale
   them to sum to +1.0 (100% of NAV notional). Within the short leg, do the
   same and scale them to sum to -1.0. Gross exposure is therefore 2.0 and net
   notional is zero.
8. If fewer than 12 markets are eligible, hold no positions.
9. Hold the weights until the next month-end decision, when the whole portfolio
   is re-ranked and re-weighted.

Implementation notes
* Sessions are the rows of the common NYSE index. Gaps are forward-filled for
  at most 5 sessions, and closes are counted on the filled series.
* lookback = 300 leaves some spare rows, so that a market with a longer gap can
  still have 252 closes. The high uses only the last 252 rows.
* A market whose 60-session volatility is zero or NaN is dropped before ranking,
  so it does not count towards N (as the extraction notes specify).
* Each leg is scaled to 1 minus 1e-12, only so that floating-point rounding
  cannot push gross exposure above the engine's limit of 2.0.
* Every decision returns a full weight vector, with zeros for unselected markets.
  The engine's forced initial decision is treated like any other.
* Futures contracts are large, so a small account cannot hold these weights
  exactly.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

HIGH_WINDOW = 252
MIN_CLOSES = 252
MAX_FILL = 5
VOL_WINDOW = 60
MIN_MARKETS = 12
LEG_NOTIONAL = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "ZF=F", "ZN=F", "ZB=F",
        "ES=F", "NQ=F", "YM=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices.ffill(limit=MAX_FILL)
        latest = filled.iloc[-1]
        closes = filled.count()
        nearness = latest / filled.iloc[-HIGH_WINDOW:].max()
        vol = filled.pct_change().iloc[-VOL_WINDOW:].std()

        target = {t: 0.0 for t in self.universe}
        eligible = [
            t for t in self.universe
            if pd.notna(latest[t]) and closes[t] >= MIN_CLOSES and vol[t] > 0.0
        ]
        if len(eligible) < MIN_MARKETS:
            return target

        # Nearest to the high first; ties go to the alphabetically earlier ticker.
        ranked = sorted(eligible, key=lambda t: (-float(nearness[t]), t))
        k = len(ranked) // 3

        for leg, sign in ((ranked[:k], 1.0), (ranked[-k:], -1.0)):
            inverse = {t: 1.0 / float(vol[t]) for t in leg}
            total = sum(inverse.values())
            for t in leg:
                target[t] = sign * LEG_NOTIONAL * inverse[t] / total
        return target
