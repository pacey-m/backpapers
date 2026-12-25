"""Climate bonds hedged against US equities with a dynamic hedge ratio.

Paper: Dutta, A., Bouri, E. I. and Noor, M. H. (2021), "Climate bond, stock,
gold, and oil markets: Dynamic correlations and hedging analyses during the
COVID-19 outbreak", Resources Policy. doi:10.1016/j.resourpol.2021.102265

Rules (meta.json "rules"):
1. Decide at the last session of each week, using daily adjusted closes of GRNB
   and SPY up to and including that date.
2. Compute daily simple returns for both ETFs on the dates where both have a
   price. Use the most recent 252 return pairs, or all available pairs if there
   are fewer. If there are fewer than 126 pairs, hold nothing (all cash).
3. Estimate an exponentially weighted covariance of GRNB with SPY and variance
   of SPY, with decay 0.94: the return pair k sessions before the newest one
   (k = 0 for the newest) gets weight 0.94^k, the weights are normalised to sum
   to 1, and no mean is subtracted.
4. Hedge ratio beta = weighted covariance(GRNB, SPY) / weighted variance(SPY).
   Clip beta to the range -1 to +1.
5. Set the GRNB weight to +1.0 (100% of NAV long) and the SPY weight to -beta.
   A positive beta means a short SPY position; a negative beta means a long SPY
   position.
6. Trade to these weights at every weekly decision date. Gross exposure is
   1 + |beta|, at most 2.

Implementation notes
* Dates missing either price are dropped before returns are computed, so nothing
  is forward-filled.
* lookback = 253 sessions gives the 252 return pairs. GRNB began trading in
  March 2017, so the engine's late-start rule (a full lookback of prices for
  every instrument) may start the backtest somewhat after the start of 2018.
  The 126-pair minimum of rule 2 is still applied.
* If the weighted variance of SPY is zero, or it or beta is not finite, both
  weights are zero.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BOND = "GRNB"
HEDGE = "SPY"
MAX_PAIRS = 252
MIN_PAIRS = 126
DECAY = 0.94
BETA_CAP = 1.0
BOND_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["GRNB", "SPY"]
    rebalance = "W"
    lookback = MAX_PAIRS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {BOND: 0.0, HEDGE: 0.0}

        both = prices[[BOND, HEDGE]].dropna()
        returns = both.pct_change().iloc[1:].iloc[-MAX_PAIRS:]
        n_pairs = len(returns)
        if n_pairs < MIN_PAIRS:
            return cash

        # Oldest pair first, so the newest has age k = 0.
        decay = DECAY ** np.arange(n_pairs - 1, -1, -1)
        decay = decay / decay.sum()
        bond = returns[BOND].to_numpy()
        hedge = returns[HEDGE].to_numpy()

        covariance = float(np.sum(decay * bond * hedge))
        variance = float(np.sum(decay * hedge * hedge))
        if not math.isfinite(variance) or variance <= 0.0:
            return cash

        beta = covariance / variance
        if not math.isfinite(beta):
            return cash
        beta = max(-BETA_CAP, min(BETA_CAP, beta))

        return {BOND: BOND_WEIGHT, HEDGE: -beta}
