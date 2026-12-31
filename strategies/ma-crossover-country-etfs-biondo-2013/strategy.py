"""7-day momentum long/short on UK, Italian, German and US equity indexes.

Paper: Biondo, A. E., Pluchino, A., Rapisarda, A. and Helbing, D. (2013),
"Are Random Trading Strategies More Successful than Technical Ones?",
PLoS ONE. doi:10.1371/journal.pone.0068344

Rules (meta.json "rules"):
1. There are four markets, each with a signal index and a traded ETF: S&P 500
   (^GSPC, trade SPY), FTSE All-Share (^FTAS, trade EWU), FTSE MIB
   (FTSEMIB.MI, trade EWI) and DAX (^GDAXI, trade EWG). The indexes always have
   weight 0.
2. At each daily close, compute for each index its momentum: the latest
   available index close minus the close seven trading observations earlier
   (lookback of 7 days, no skipped day, no smoothing).
3. If an index's momentum is positive, predict a rise and hold its ETF long. If
   it is negative, predict a fall and hold the ETF short. If it is exactly zero,
   hold nothing in that market (our choice).
4. Re-evaluate every market every trading day and set the new positions
   accordingly, with no holding period, threshold, filter or stop. Orders
   execute at the next session's close (engine timing).
5. Each market gets a fixed 25% of NAV in absolute value (weight +0.25, -0.25 or
   0), so gross exposure is at most 100%. There is no volatility scaling, and
   unused capital stays in cash (our choice).

Implementation notes
* Each signal uses that index's own non-missing closes up to the decision date:
  NaNs are dropped (no forward-fill here), then the latest close is compared
  with the one seven observations before it. Values already forward-filled by
  the engine are left as they are.
* A market has weight 0 if its index has fewer than 8 observations in the window
  or its ETF has no price on the decision date.
* The full target weights are returned every day, so positions are reset to
  25% of NAV daily.
* lookback = 30 sessions leaves ample room for the 8 observations needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_LAG = 7
SLICE = 0.25
MARKETS = (
    ("^GSPC", "SPY"),
    ("^FTAS", "EWU"),
    ("FTSEMIB.MI", "EWI"),
    ("^GDAXI", "EWG"),
)


class Strategy(BaseStrategy):
    universe = ["SPY", "EWU", "EWI", "EWG", "^GSPC", "^FTAS", "FTSEMIB.MI", "^GDAXI"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        for index, etf in MARKETS:
            closes = prices[index].dropna()
            if len(closes) <= MOMENTUM_LAG or pd.isna(prices[etf].iloc[-1]):
                continue
            momentum = float(closes.iloc[-1] - closes.iloc[-1 - MOMENTUM_LAG])
            if momentum > 0.0:
                target[etf] = SLICE
            elif momentum < 0.0:
                target[etf] = -SLICE
        return target
