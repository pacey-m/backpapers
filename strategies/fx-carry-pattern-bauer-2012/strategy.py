"""Dollar carry on sterling, euro and Canadian dollar.

Paper: Bauer, G. H. and Diez de los Rios, A. (2012), "An International Dynamic
Term Structure Model with Economic Restrictions and Unspanned Risks", Bank of
Canada Working Paper 2012-5. doi:10.34989/swp-2012-5

The paper measures the pattern but tests no trade on it: the trading rule is ours.

Rules (meta.json "rules"):
1. Trade three currencies against the US dollar: sterling (GBP_USD), euro
   (EUR_USD) and Canadian dollar (USD_CAD). Each has its own slice of one third
   of NAV (equal slices are our choice).
2. At the last session of each month, give each foreign currency a direction
   from its interest rate minus the US rate: +1 (long the currency, short
   dollars) if positive, -1 (short the currency, long dollars) if negative, 0 if
   equal (trading only the sign is our choice). For GBP_USD and EUR_USD the
   pair's position has the same sign as the direction; for USD_CAD it has the
   opposite sign.
3. Each monthly direction is held for one year, matching the one-year return the
   paper predicts. This is done with twelve overlapping monthly slices, so a
   currency's target is one third of NAV times the average of its directions at
   the latest twelve month-ends, the current one included (overlapping slices
   are our choice).
4. Rebalance monthly to these targets. There are no other filters, stops or
   volatility scaling, and any part of a slice not held because old and new
   directions offset stays in cash (monthly trading of the slices is our choice).

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). For GBP_USD and EUR_USD that is the
  foreign rate minus the US rate. For USD_CAD it is the US rate minus the
  Canadian rate, the negative of the currency's gap, and the pair's position is
  also opposite to the direction. The two signs cancel, so for all three pairs
  the pair's weight is (1/3) * mean(sign(carry)).
* A month-end value is the rate difference on the last session of the calendar
  month, taken from ctx.carry_history. The decision date's value comes from
  ctx.carry. A missing difference uses the latest earlier value.
* A pair has no position until 12 month-end observations exist.
* The engine's one forced initial decision is not a month-end; there the latest
  known difference stands in for the current month's.
* The signal uses interest rates only, so lookback (prices) is minimal.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS = 12
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["GBP_USD", "EUR_USD", "USD_CAD"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        history = ctx.carry_history
        if history is None:
            return {pair: 0.0 for pair in self.universe}

        earlier = history.loc[history.index < ctx.date].reindex(columns=self.universe)
        today = pd.DataFrame(
            [[ctx.carry.get(pair, np.nan) for pair in self.universe]],
            index=pd.DatetimeIndex([ctx.date]),
            columns=self.universe,
            dtype=float,
        )
        rates = pd.concat([earlier, today]).ffill()
        month_end = rates.groupby(rates.index.to_period("M")).last()

        target: dict[str, float] = {}
        for pair in self.universe:
            gaps = month_end[pair].dropna()
            if len(gaps) < MONTHS:
                target[pair] = 0.0
                continue
            directions = np.sign(gaps.iloc[-MONTHS:].to_numpy(dtype=float))
            target[pair] = float(SLICE * directions.mean())
        return target
