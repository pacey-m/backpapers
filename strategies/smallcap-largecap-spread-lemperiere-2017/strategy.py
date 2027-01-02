"""Small-minus-large US index spreads at constant risk.

Paper: Lempérière, Y., Deremble, C., Nguyen, T. T., Seager, P., Potters, M. and
Bouchaud, J. P. (2017), "Risk Premia: Asymmetric Tail Risks and Excess Returns",
Quantitative Finance 17(1), 1-14. arXiv:1409.7720

Rules (meta.json "rules"):
1. Hold two market-neutral pairs at all times, with no entry or exit signal.
   S&P pair: long the small-cap index (IJR, S&P SmallCap 600), short the
   large-cap index (SPY, S&P 500). Russell pair: long the small-cap index (IWM,
   Russell 2000), short the large-cap index (IWB, Russell 1000). Within each
   pair the two legs have equal dollar amounts, and no mid-cap position is held.
   The exact indices within each family and the ETFs are our choice (our choice).
2. On each session, compute for each pair the daily return of its bare spread:
   the small-cap ETF's daily return minus the large-cap ETF's daily return, from
   adjusted closes, for every day up to and including the decision date.
3. For each pair separately, estimate the spread's volatility as an exponential
   moving average with a 20-day span of the absolute value of its bare daily
   returns, then annualise it: sigma = average absolute return x sqrt(pi/2) x
   sqrt(252). The span convention and the conversion to a standard deviation are
   ours (our choice). At least 20 spread returns are required.
4. Every session, size each pair on its own volatility: s = min(1.0, 0.05 /
   sigma). The 5% annual volatility target, the cap of 1.0 and daily resizing are
   ours (our choice), since the paper gives no risk level.
5. Give the two pairs equal risk budgets: each leg has size w = 0.5 x s of its
   own pair. Target weights are +w(S&P) in IJR, -w(S&P) in SPY, +w(Russell) in
   IWM and -w(Russell) in IWB, and the rest stays uninvested. Combining the two
   pairs half and half is our choice (our choice), because the paper reports each
   portfolio separately.

Implementation notes
* The four ETFs' closes are aligned on common sessions before computing simple
  daily returns.
* "Every day up to and including the decision date" is implemented with
  expanding = True: the exponential average runs over the whole price history
  the engine provides. It uses pandas' adjusted weighting (adjust=True).
* lookback = 21 closes gives the 20 spread returns required at the first decision.
* A pair whose sigma is unavailable or zero gets zero weight; the other pair
  keeps its own half budget.
* Target weights are sent every session, with no rebalancing band.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = (("IJR", "SPY"), ("IWM", "IWB"))  # (small cap, large cap)
EWM_SPAN = 20
MIN_RETURNS = 20
TARGET_VOL = 0.05
MAX_SIZE = 1.0
PAIR_BUDGET = 0.5
ANNUALISE = math.sqrt(math.pi / 2.0) * math.sqrt(252.0)


class Strategy(BaseStrategy):
    universe = ["IJR", "SPY", "IWM", "IWB"]
    rebalance = "D"
    lookback = MIN_RETURNS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe].dropna()
        returns = closes.pct_change().iloc[1:]
        target = {ticker: 0.0 for ticker in self.universe}
        for small, large in PAIRS:
            spread = returns[small] - returns[large]
            if len(spread) < MIN_RETURNS:
                continue
            average_abs = spread.abs().ewm(span=EWM_SPAN, adjust=True, min_periods=MIN_RETURNS).mean()
            sigma = float(average_abs.iloc[-1]) * ANNUALISE
            if not math.isfinite(sigma) or sigma <= 0.0:
                continue
            leg = PAIR_BUDGET * min(MAX_SIZE, TARGET_VOL / sigma)
            target[small] = leg
            target[large] = -leg
        return target
