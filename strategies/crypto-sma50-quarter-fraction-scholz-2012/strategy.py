"""Long-or-cash SMA timing with a 25% fixed fraction on Bitcoin and Ether.

Paper: Scholz, P. (2012), "Size matters! How position sizing determines risk and
return of technical timing strategies", CPQF Working Paper Series No. 31,
Frankfurt School of Finance & Management.
https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf

Rules (meta.json "rules"):
1. Split the capital into two equal halves, one for BTC-USD and one for ETH-USD,
   each run as a separate trading account (our choice of markets and split).
2. Every calendar day, for each coin, compute the simple average of the 5 daily
   closes before today (today's close is excluded).
3. If today's close is greater than or equal to that average, the coin's account
   is long; if it is below, the account is entirely in cash. Never go short.
4. When a coin's account turns from cash to long, buy the coin with 25% of that
   account, which is a weight of 12.5% of NAV; the rest stays in cash. No
   leverage is used, so total exposure is at most 25% of NAV.
5. Do not resize a position while its signal stays long: the weight drifts with
   the price until the sell signal. On days when neither coin's signal changes,
   send no orders. When only one coin changes, leave the other coin's position
   at its current drifted weight.
6. When the signal turns to cash, close the whole position. There are no
   stop-losses or other filters. Each coin is expected to be out of the market a
   little under half of the time.

Implementation notes
* A coin's current state is read from ctx.holdings: held means long, not held
  means cash. An order is sent only when the signal differs from that state.
* A value of None keeps a coin's position untouched at its drifted weight, so no
  weight has to be estimated.
* Every entry uses 12.5% of total NAV, the simplest reading of rule 4; the two
  accounts' balances are not tracked separately. The 25% total exposure limit
  applies at entry, and drift can move it afterwards.
* If any of the 6 closes needed for a coin is missing, its position is left
  unchanged.
* On the first decision nothing is held, so every coin with a long signal is
  opened.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 5
ENTRY_WEIGHT = 0.125


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = SMA_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        orders: dict[str, float | None] = {}
        for ticker in self.universe:
            orders[ticker] = None
            recent = prices[ticker].iloc[-(SMA_DAYS + 1):]
            if len(recent) < SMA_DAYS + 1 or recent.isna().any():
                continue
            signal_long = float(recent.iloc[-1]) >= float(recent.iloc[:-1].mean())
            held = ctx.holdings.get(ticker, 0.0) > 0.0
            if signal_long and not held:
                orders[ticker] = ENTRY_WEIGHT
            elif held and not signal_long:
                orders[ticker] = 0.0
        if all(order is None for order in orders.values()):
            return None
        return orders
