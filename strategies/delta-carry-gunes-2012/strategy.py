"""G10 Delta Carry: buy the daily rate risers, sell the fallers.

Paper: Gunes, D. (2012), "Understanding Carry Trade Risks Using Bayesian
Methods: A Comparison with Other Portfolio Risks from Currency, Commodity and
Stock Markets". doi:10.7916/d87m0fzb

Rules (meta.json "rules"):
1. Trade nine currencies against the US dollar: EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK and SEK. The dollar is the funding currency and is not ranked itself
   (our reading of the paper's dollar-investor setup).
2. On every forex session t, compute for each currency its short-term rate minus
   the US dollar rate, using the engine's rate differences. The signal is that
   value on t minus the value on the previous session. This orders the currencies
   the same way as the one-day change in their own short rates.
3. Sort the nine signals. The three largest get a weight of +1/3 each in the
   currency, the three smallest get -1/3 each, and the middle three get zero (the
   1/3 scale is our choice). Being long a currency means a positive weight on
   XXX_USD or a negative weight on USD_XXX.
4. Ties (our choice): currencies with the same signal share equally the weights
   of the rank positions they occupy together. For example, if one rate rose and
   the other eight were unchanged, the riser gets +1/3 and the other two long
   slots and three short slots are averaged over the eight tied currencies. If
   all nine signals are equal, hold nothing.
5. Rebalance every session to the new targets, with no filter, stop or
   volatility scaling. Trades execute at the next session's close.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). "Currency minus USD" is therefore the
  carry itself for XXX_USD pairs and its negative for USD_XXX pairs. The pair
  weight is flipped the same way.
* The previous session's value is the last row of ctx.carry_history dated before
  the decision date.
* One-day changes are rounded to 8 decimals before ranking, so floating-point
  noise does not break ties.
* Tie averaging uses slots of +1, 0 and -1 that are divided by 3 afterwards. If
  all signals are equal, every weight is therefore exactly zero.
* A currency whose rate difference is missing on either day is left out. With
  fewer than six currencies left, or no previous session, nothing is held. With
  other than nine currencies, the number of middle (zero) slots changes.
* Flat days return explicit zero weights, so earlier positions are closed.
* The signal comes from the rates only; lookback is just a short price window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIDE = 3              # currencies bought and currencies sold
SLOT_WEIGHT = 1.0 / 3.0
ROUND_DECIMALS = 8


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}

        history = ctx.carry_history
        if history is None:
            return target
        earlier = history.loc[history.index < ctx.date]
        if earlier.empty:
            return target
        previous = earlier.iloc[-1]

        # +1 when the currency is the base (XXX_USD), -1 when it is the quote (USD_XXX).
        sign = {pair: 1.0 if pair.endswith("_USD") else -1.0 for pair in self.universe}
        change = pd.Series(
            {
                pair: sign[pair] * (float(ctx.carry.get(pair, np.nan)) - float(previous.get(pair, np.nan)))
                for pair in self.universe
            },
            dtype=float,
        )
        signal = change[np.isfinite(change)].round(ROUND_DECIMALS)
        if len(signal) < 2 * SIDE:
            return target

        ordered = signal.sort_values(ascending=False, kind="stable")
        slots = pd.Series(
            [1.0] * SIDE + [0.0] * (len(ordered) - 2 * SIDE) + [-1.0] * SIDE,
            index=ordered.index,
        )
        shared = slots.groupby(ordered).transform("mean")

        for pair, slot in shared.items():
            target[pair] = sign[pair] * float(slot) * SLOT_WEIGHT
        return target
