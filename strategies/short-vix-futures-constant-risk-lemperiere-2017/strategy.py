"""Short VIX futures at constant risk (through VIXY).

Paper: Lempérière, Y., Deremble, C., Nguyen, T. T., Seager, P., Potters, M. and
Bouchaud, J. P. (2017), "Risk Premia: Asymmetric Tail Risks and Excess Returns",
Quantitative Finance 17(1), 1-14. arXiv:1409.7720

Rules (meta.json "rules"):
1. The only position is a short position in VIXY (standing in for VIX futures).
   There is no entry or exit signal: the strategy is always short once enough
   history exists, and the rest of the capital stays in cash.
2. On each session, compute VIXY's daily simple returns from adjusted closes up
   to and including that session. Estimate its volatility as the exponential
   moving average of the absolute daily returns with a span of 20 sessions (our
   choice of smoothing constant), turned into an annualised standard deviation
   by multiplying by sqrt(pi/2) and by sqrt(252) (our choice). Require at least
   20 returns; before that, hold nothing.
3. Set the VIXY weight to minus 10% divided by that annualised volatility, so the
   position runs at roughly constant risk (the 10% target is our choice). Apply
   no other filter or stop; the weight is only limited to the range from -2 to 0.
4. Recompute and reset the weight every session (daily resizing is our choice).

Implementation notes
* The exponential average is recursive (adjust=False) and runs over every return
  since the price history begins (expanding = True), seeded with the first one.
* lookback = 21 closes give the 20 returns the first estimate needs.
* If the volatility estimate is missing or zero, the weight is 0.
* The target weight is returned on every session, so the position is reset daily.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VIXY"
EMA_SPAN = 20
MIN_RETURNS = 20
TARGET_VOL = 0.10
ANNUALISATION = 252
MIN_WEIGHT = -2.0
MAX_WEIGHT = 0.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = MIN_RETURNS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[TICKER].dropna().pct_change().iloc[1:]
        if len(returns) < MIN_RETURNS:
            return {TICKER: 0.0}

        average = returns.abs().ewm(span=EMA_SPAN, adjust=False, min_periods=MIN_RETURNS).mean()
        vol = float(average.iloc[-1]) * math.sqrt(math.pi / 2.0) * math.sqrt(ANNUALISATION)
        if not math.isfinite(vol) or vol <= 0.0:
            return {TICKER: 0.0}

        weight = -TARGET_VOL / vol
        return {TICKER: float(min(max(weight, MIN_WEIGHT), MAX_WEIGHT))}
