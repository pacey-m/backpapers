"""Delta-neutral 2x ETF pairs on Treasuries and precious metals.

Paper: Avellaneda, M. and Zhang, S. (2010), "Path-Dependence of Leveraged ETF
Returns", SIAM Journal on Financial Mathematics 1, 586-603.
doi:10.1137/090760805

Rules (meta.json "rules"):
1. Trade four pairs (TLT/UBT, IEF/UST, GLD/UGL, SLV/AGQ), each made of a long
   position in the unleveraged ETF and a short position in its 2x fund. Each
   pair gets an equal share (our choice): at a reset its long leg is +25% of NAV.
2. At a reset, the short position in the 2x fund has a dollar value equal to the
   long leg divided by the leverage of 2, that is -12.5% of NAV, so the pair has
   no net exposure to the underlying. Total gross exposure when all pairs are
   freshly reset is 150% of NAV. All pairs are opened this way on the first
   decision date.
3. At each daily close, measure each pair's net exposure as the value of the
   long leg minus 2 times the absolute value of the short leg, divided by the
   value of the long leg (notional defined this way is our choice). In price
   terms since the pair's last reset, its absolute value is
   |(L_t/L_0)/(S_t/S_0) - 1|, where S is the ETF, L is the 2x fund and date 0 is
   the close at which the reset traded.
4. If a pair's absolute net exposure is above 5% of notional, reset that pair to
   +25% and -12.5% of NAV. Otherwise leave its holdings as they are, with no
   trade. Each pair is checked on its own, and if no pair breaches the band the
   function returns no change.

Implementation notes
* Net exposure is computed from ctx.holdings as
  1 - 2 * |fund weight| / ETF weight. Both weights drift with prices from the
  close at which the reset traded and share the same NAV, so this equals the
  price-ratio form in rule 3 without storing a reset date.
* Orders fill at the next session's close, so they are already in ctx.holdings
  at the following decision and a pending reset cannot be triggered twice.
* A pair that does not have a long ETF leg and a short fund leg is (re)opened;
  this covers the first decision date.
* A pair that is not reset is returned as None for both legs, so it is not
  traded. A pair with a missing latest price is also left unchanged.
* Only the latest close is needed, so lookback is short.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# (unleveraged ETF, 2x daily fund)
PAIRS = (("TLT", "UBT"), ("IEF", "UST"), ("GLD", "UGL"), ("SLV", "AGQ"))
LEVERAGE = 2.0
LONG_WEIGHT = 0.25
SHORT_WEIGHT = -LONG_WEIGHT / LEVERAGE
BAND = 0.05


class Strategy(BaseStrategy):
    universe = ["TLT", "UBT", "IEF", "UST", "GLD", "UGL", "SLV", "AGQ"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        latest = prices.iloc[-1]
        target: dict[str, float | None] = {ticker: None for ticker in self.universe}
        reset_any = False
        for etf, fund in PAIRS:
            if pd.isna(latest[etf]) or pd.isna(latest[fund]):
                continue
            long_weight = ctx.holdings.get(etf, 0.0)
            short_weight = ctx.holdings.get(fund, 0.0)
            if long_weight > 0.0 and short_weight < 0.0:
                net_exposure = 1.0 - LEVERAGE * abs(short_weight) / long_weight
                if abs(net_exposure) <= BAND:
                    continue
            target[etf] = LONG_WEIGHT
            target[fund] = SHORT_WEIGHT
            reset_any = True
        return target if reset_any else None
