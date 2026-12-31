"""7-day momentum long/short on US, UK, German and Italian equities.

Paper: Biondo, A. E., Pluchino, A., Rapisarda, A. and Helbing, D. (2013), "Are
Random Trading Strategies More Successful than Technical Ones?", PLoS ONE.
doi:10.1371/journal.pone.0068344 (arXiv:1303.4351)

Rules (meta.json "rules"):
1. Trade four equity markets separately, using the adjusted daily closes of SPY
   (US), EWU (UK), EWG (Germany) and EWI (Italy) as both signal and traded
   instrument.
2. At each daily close t, compute for each ETF the momentum
   M(t) = close(t) - close(t-7), where t-7 is the close seven sessions earlier.
3. If M(t) > 0, predict a rise and hold that market long; if M(t) < 0, predict a
   fall and hold it short; if M(t) is exactly zero, hold nothing in it (our
   choice for the zero case).
4. Give each market an absolute weight of 0.25 (+0.25 long, -0.25 short), so
   gross exposure is at most 1 (our choice).
5. Recompute the signals and set the target weights every session; no filter,
   stop or volatility scaling is applied. The strategy is essentially always in
   the market, long or short.

Implementation notes
* close(t) is the last row of the window and close(t-7) is the eighth row from
  the end, so lookback = 8.
* An ETF without 8 valid closes gets weight 0. The weight of a market with no
  position is not redistributed to the others.
* Target weights are returned on every call, so positions that drifted are reset
  to +/-0.25 each session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_SESSIONS = 7
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["SPY", "EWU", "EWG", "EWI"]
    rebalance = "D"
    lookback = MOMENTUM_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].iloc[-(MOMENTUM_SESSIONS + 1):]
            if len(closes) < MOMENTUM_SESSIONS + 1 or closes.isna().any():
                target[ticker] = 0.0
                continue
            momentum = float(closes.iloc[-1] - closes.iloc[0])
            if momentum > 0.0:
                target[ticker] = SLICE
            elif momentum < 0.0:
                target[ticker] = -SLICE
            else:
                target[ticker] = 0.0
        return target
