"""Cross-asset futures carry within sectors.

Paper: Berge, T. J., Jordà, Ò. and Taylor, A. M. (2011), "Currency Carry Trades",
NBER International Seminar on Macroeconomics. doi:10.1086/658309
(The paper studies currencies; applying carry to these futures is the extension
described in meta.json.)

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using data up to and including
   that day.
2. The groups are: equity indices (ES=F, NQ=F, RTY=F), Treasuries (ZT=F, ZN=F,
   ZB=F), energy (CL=F, NG=F), metals (GC=F, HG=F), grains (ZC=F, ZS=F, ZW=F)
   and livestock (LE=F, HE=F).
3. Carry is each market's annualised roll yield (front contract against next
   contract, positive = backwardation) as given on the decision date.
4. Volatility is the standard deviation of the last 60 daily returns of the
   front-contract series, multiplied by the square root of 252.
5. A market is eligible if it has a roll yield on the decision date and 60 daily
   returns with a positive volatility. A group with fewer than two eligible
   markets holds nothing.
6. In each group with at least two eligible markets, go long the one with the
   highest roll yield and short the one with the lowest. In groups of three the
   middle market has zero weight. If the highest and lowest roll yields are
   equal, the group holds nothing.
7. The absolute weight of each selected market is (0.10 / 6) divided by its
   annualised volatility, capped at 0.50 of NAV. Long positions take a positive
   sign and short positions a negative sign. A group holding nothing does not
   pass its budget to the other groups.
8. If the sum of absolute weights exceeds 2.0, multiply all weights by 2.0
   divided by that sum. Otherwise do not scale up.
9. All unselected markets have zero weight. Positions are held until the next
   month-end.

Implementation notes
* Daily returns are simple returns of each back-adjusted front series. Missing
  prices are dropped per market before taking the last 60 returns.
* Volatility is the sample standard deviation (ddof = 1).
* Roll yields come from ctx.carry; a missing or non-finite value makes the market
  ineligible.
* If two markets tie for the highest (or lowest) roll yield while the group's
  highest and lowest differ, the one listed first in the group is chosen.
* A full set of target weights is returned on every decision, including the
  engine's forced first decision (which need not be a month-end).
* lookback = 80 sessions leaves some room for missing prices beyond the 61
  needed for 60 returns.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GROUPS = (
    ("ES=F", "NQ=F", "RTY=F"),
    ("ZT=F", "ZN=F", "ZB=F"),
    ("CL=F", "NG=F"),
    ("GC=F", "HG=F"),
    ("ZC=F", "ZS=F", "ZW=F"),
    ("LE=F", "HE=F"),
)
VOL_WINDOW = 60
ANNUALISATION = 252.0
GROUP_RISK = 0.10 / 6
MAX_MARKET_WEIGHT = 0.50
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [ticker for group in GROUPS for ticker in group]
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        for group in GROUPS:
            carry: dict[str, float] = {}
            vol: dict[str, float] = {}
            for ticker in group:
                roll_yield = ctx.carry.get(ticker)
                if roll_yield is None or not math.isfinite(roll_yield):
                    continue
                returns = prices[ticker].dropna().pct_change().dropna().iloc[-VOL_WINDOW:]
                if len(returns) < VOL_WINDOW:
                    continue
                annual_vol = float(returns.std()) * math.sqrt(ANNUALISATION)
                if not math.isfinite(annual_vol) or annual_vol <= 0.0:
                    continue
                carry[ticker] = float(roll_yield)
                vol[ticker] = annual_vol

            if len(carry) < 2:
                continue
            long_leg = max(carry, key=lambda t: carry[t])
            short_leg = min(carry, key=lambda t: carry[t])
            if carry[long_leg] == carry[short_leg]:
                continue

            target[long_leg] = min(GROUP_RISK / vol[long_leg], MAX_MARKET_WEIGHT)
            target[short_leg] = -min(GROUP_RISK / vol[short_leg], MAX_MARKET_WEIGHT)

        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            target = {ticker: w * scale for ticker, w in target.items()}
        return target
