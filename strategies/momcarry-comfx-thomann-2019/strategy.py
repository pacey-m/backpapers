"""Momentum and carry composite on commodity and currency futures.

Paper: Thomann, A. (2019), "Factor-based tactical bond allocation and interest
rate risk management", The Journal of Investment Strategies.
doi:10.21314/jois.2019.112
(The paper studies government bonds; applying its composite-factor idea to
commodity and currency futures is an extension, see meta.json "deviations".)

Rules (meta.json "rules"):
1. Markets: CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F, 6A=F and
   6C=F. Decide on the last session of each month.
2. Momentum signal: take each market's month-end closes (the close on the last
   session of each month, back-adjusted prices). Compute the latest month-end
   close divided by the month-end close 12 months earlier, minus 1. The signal
   is +1 if this is positive, -1 if negative and 0 if exactly zero.
3. Carry signal: read the market's annualised roll yield (front against next
   contract, positive = backwardation) on the decision date. The signal is +1 if
   positive, -1 if negative and 0 if zero or unavailable.
4. Composite score: the simple average of the momentum and carry signals. It is
   -1, -0.5, 0, +0.5 or +1, so a market whose two signals disagree gets no
   position.
5. Volatility: the sample standard deviation of the last 63 daily simple returns
   up to and including the decision date, multiplied by the square root of 252.
6. Weight of each market (notional, fraction of NAV): composite score x
   (0.20 / volatility) / 11. The divisor is always 11, so every market has the
   same risk budget and unused budgets are not redistributed.
7. If a market has fewer than 13 month-end closes or 63 daily returns, or its
   volatility is zero or unavailable, its weight is 0.
8. Gross exposure cap: if the sum of absolute weights exceeds 2.0, multiply all
   weights by 2.0 divided by that sum.
9. Hold the positions until the next month-end decision. Capital not used earns
   nothing.

Implementation notes
* Month-end closes are the last available row of each calendar month in the
  window. The decision date's close is the latest one, so it is compared with
  the 13th-from-last. (On the engine's forced initial decision, which is not a
  month-end, the latest close stands in for the current month-end close.)
* Daily returns are ratios of consecutive back-adjusted closes of each market,
  after dropping that market's missing values.
* Carry is ctx.carry; a missing or NaN value gives a carry signal of 0, so the
  composite is then half the momentum signal.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
VOL_WINDOW = 63
ANNUALISATION = 252.0
VOL_SCALE = 0.20
RISK_BUDGETS = 11
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "LE=F",
        "6E=F", "6J=F", "6A=F", "6C=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets = {t: self._market_weight(prices[t].dropna(), ctx.carry.get(t))
                   for t in self.universe}
        gross = sum(abs(w) for w in targets.values())
        if gross > MAX_GROSS:
            targets = {t: w * MAX_GROSS / gross for t, w in targets.items()}
        return targets

    def _market_weight(self, close: pd.Series, carry: float | None) -> float:
        month_end = close.groupby(close.index.to_period("M")).last()
        returns = close.pct_change().dropna()
        if len(month_end) < MOMENTUM_MONTHS + 1 or len(returns) < VOL_WINDOW:
            return 0.0

        vol = float(returns.iloc[-VOL_WINDOW:].std(ddof=1)) * math.sqrt(ANNUALISATION)
        if not math.isfinite(vol) or vol <= 0.0:
            return 0.0

        change = float(month_end.iloc[-1] / month_end.iloc[-1 - MOMENTUM_MONTHS]) - 1.0
        if not math.isfinite(change):
            return 0.0
        momentum_signal = float(np.sign(change))

        carry_signal = 0.0
        if carry is not None and math.isfinite(carry):
            carry_signal = float(np.sign(carry))

        score = (momentum_signal + carry_signal) / 2.0
        return float(score * (VOL_SCALE / vol) / RISK_BUDGETS)
