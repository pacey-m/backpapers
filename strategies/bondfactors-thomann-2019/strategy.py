"""Four-factor composite timing of government bonds.

Paper: Thomann, A. (2019), "Factor-based tactical bond allocation and interest
rate risk management", The Journal of Investment Strategies.
doi:10.21314/jois.2019.112

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. Month-end prices are the closes
   on the last session of each calendar month, with the decision date as the
   latest one. Each 12-month return is the latest month-end close divided by the
   month-end close 12 months earlier, minus 1.
2. Factor 1, bond momentum: bullish (1) if the 12-month return of ZN=F is above
   0, otherwise 0.
3. Factor 2, bond carry: bullish (1) if the annualised roll yield of ZN=F on the
   decision date is above 0, otherwise 0.
4. Factor 3, equity market: bullish for bonds (1) if the 12-month return of ES=F
   is below 0, otherwise 0.
5. Factor 4, commodity prices: compute the 12-month returns of CL=F and HG=F and
   take their simple average. Bullish for bonds (1) if the average is below 0,
   otherwise 0.
6. The composite is the equal-weighted average of the four factor values, so it
   is 0, 0.25, 0.5, 0.75 or 1.
7. The target weight of ZN=F equals the composite, as notional exposure in NAV.
   The rest is cash. There are no short positions and no leverage.
8. ES=F, CL=F and HG=F always have weight 0. The position is expected to be fully
   out in some months and partly in cash in most months, with average exposure of
   roughly half.
9. Until all inputs are available (13 month-end closes for each return and a roll
   yield for ZN=F), hold nothing.

Implementation notes
* A month-end close is the last row of each calendar month in the window. The
  engine's one forced initial decision is not a month-end; there the decision
  date's close stands in for the current month-end close.
* A month-end close used in a ratio that is missing or not positive makes the
  inputs unavailable, so nothing is held.
* The roll yield is ctx.carry["ZN=F"], the value the engine reports as known on
  the decision date. The engine passes no earlier values, so if it is missing,
  nothing is held.
* A return or roll yield of exactly 0 is not bullish.
* lookback = 300 sessions always contains at least 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = 12
BOND = "ZN=F"
EQUITY = "ES=F"
COMMODITIES = ["CL=F", "HG=F"]
FACTOR_COUNT = 4


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ES=F", "CL=F", "HG=F"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        month_end = prices.loc[~prices.index.to_period("M").duplicated(keep="last")]
        if len(month_end) < RETURN_MONTHS + 1:
            return flat
        latest = month_end.iloc[-1]
        earlier = month_end.iloc[-(RETURN_MONTHS + 1)]
        for ticker in self.universe:
            for price in (float(latest[ticker]), float(earlier[ticker])):
                if not math.isfinite(price) or price <= 0.0:
                    return flat

        roll_yield = ctx.carry.get(BOND)
        if roll_yield is None or not math.isfinite(roll_yield):
            return flat

        returns = latest / earlier - 1.0
        commodity_return = sum(float(returns[t]) for t in COMMODITIES) / len(COMMODITIES)
        factors = [
            float(returns[BOND]) > 0.0,
            float(roll_yield) > 0.0,
            float(returns[EQUITY]) < 0.0,
            commodity_return < 0.0,
        ]
        composite = sum(1 for bullish in factors if bullish) / FACTOR_COUNT
        return {**flat, BOND: float(composite)}
