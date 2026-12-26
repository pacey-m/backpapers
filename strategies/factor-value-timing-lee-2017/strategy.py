"""Timing equity factors with a price-based value signal.

Paper: Lee, W. (2017), "Practical Applications of Factors Timing Factors",
Practical Applications 5(3). doi:10.3905/pa.5.3.245

Rules (meta.json "rules"):
1. Trade five factor spreads: IWD, IWM, MTUM, QUAL and USMV, each measured and
   traded against SPY.
2. On the last session of each month, for each factor ETF compute the daily
   series x = ln(adjusted close of the ETF) - ln(adjusted close of SPY) over the
   latest 630 sessions, including the decision date.
3. The valuation gap is today's x minus the simple mean of x over those 630
   sessions.
4. If the gap is below zero the factor counts as cheap (signal +1). If it is
   above zero it counts as expensive (signal -1). If it is exactly zero the
   signal is 0.
5. Each factor ETF gets a target weight of 0.20 times its signal.
6. SPY gets a target weight of minus 0.20 times the sum of the five signals, so
   the ETF legs are hedged dollar for dollar and SPY is netted into one position.
7. Gross exposure is at most 2. Uninvested capital stays in cash. No volatility
   scaling is applied.
8. If any of the six tickers has fewer than 630 sessions of prices at a decision
   date, hold no positions.

Implementation notes
* Each spread uses the last 630 rows where both the ETF and SPY have prices; the
  mean includes the current observation.
* A full set of target weights, zeros included, is returned at every decision.
* SPY's weight is the net hedge, between -1.0 and +1.0, so gross exposure never
  exceeds 2.
* The engine's one forced initial decision, before the backtest starts, is not a
  month-end; the same rule is applied there to the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FACTORS = ["IWD", "IWM", "MTUM", "QUAL", "USMV"]
HEDGE = "SPY"
WINDOW = 630
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["IWD", "IWM", "MTUM", "QUAL", "USMV", "SPY"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}
        signals: dict[str, int] = {}
        for ticker in FACTORS:
            pair = prices[[ticker, HEDGE]].dropna()
            if len(pair) < WINDOW:
                return flat
            pair = pair.iloc[-WINDOW:]
            x = np.log(pair[ticker]) - np.log(pair[HEDGE])
            gap = float(x.iloc[-1] - x.mean())
            if gap < 0.0:
                signals[ticker] = 1
            elif gap > 0.0:
                signals[ticker] = -1
            else:
                signals[ticker] = 0

        target = {ticker: SLICE * signal for ticker, signal in signals.items()}
        target[HEDGE] = -SLICE * sum(signals.values())
        return target
