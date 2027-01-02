"""Double short of leveraged energy ETFs (DIG and DUG).

Paper: Guo, K. and Leung, T. (2016), "Understanding the Tracking Errors of
Commodity Leveraged ETFs", Commodities, Energy and Environmental Finance,
Fields Institute Communications (Springer), 39-63. arXiv:1610.09404

Rules (meta.json "rules"):
1. Trade one pair of leveraged ETFs on the same reference: DIG (2x long oil and
   gas) and DUG (2x inverse oil and gas).
2. Open the pair with equal short positions: weight -0.5 in DIG and -0.5 in DUG
   (the weight -beta_minus / (beta_plus - beta_minus) equals one half for a
   +2/-2 pair). Gross exposure is 1.0 and the rest of the capital stays
   uninvested.
3. Hold each position for 5 sessions without rebalancing in between, then reset
   both legs to -0.5. This is done on the last session of each week (our choice:
   back-to-back weekly periods instead of a new 5-day window starting every
   day).
4. The pair is held at all times: there is no signal, volatility filter, trend
   filter or stop.

Implementation notes
* rebalance = "W": the 5-session holding period is the calendar week, so it has
  4 sessions in holiday weeks. The weights drift between weekly decisions.
* Every decision returns both target weights (never "no change"), so the drifted
  positions are reset each week. This includes the engine's forced first
  decision, which need not fall on a week's last session.
* If either ETF has no price on the decision date, neither is held.
* Only the decision date's close is used, so lookback = 1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_ETF = "DIG"
INVERSE_ETF = "DUG"
LEG_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["DIG", "DUG"]
    rebalance = "W"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[[LONG_ETF, INVERSE_ETF]].iloc[-1].to_numpy(dtype=float)
        if not np.isfinite(close).all():
            return {LONG_ETF: 0.0, INVERSE_ETF: 0.0}
        return {LONG_ETF: LEG_WEIGHT, INVERSE_ETF: LEG_WEIGHT}
