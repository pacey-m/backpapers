"""5/20-day moving-average crossover on non-equity futures (long or flat).

Paper: Miao, X. (2026), "Accessibility-Driven Consensus in Trading Signals: A
Strict Intersection Approach from Global Financial Apps", Modern Economics &
Management Forum 7(6). doi:10.32629/memf.v7i6.5722

Rules (meta.json "rules"):
1. Trade twelve futures, each judged only on its own price history (single-asset
   trend following): ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F,
   6J=F and 6A=F, using the back-adjusted daily closes of the front contract
   (choice of markets is ours).
2. Every session, compute for each market SMA5, the simple mean of its last 5
   daily closes, and SMA20, the simple mean of its last 20 daily closes, both
   including the current close.
3. Entry: a market becomes long when SMA5 crosses above SMA20, that is, SMA5 is
   greater than SMA20 after having been below it.
4. Exit: a long market goes to zero when SMA5 crosses below SMA20. There are no
   short positions, stops or other filters, so each market's state is long if
   the latest strict inequality between the two averages is SMA5 above SMA20,
   and flat if it is SMA5 below SMA20. Each market is expected to be out roughly
   half of the time (our expectation, not from the paper).
5. Each market has a fixed slice of one twelfth of NAV in notional exposure:
   weight +1/12 when long and 0 when flat. Slices of flat markets are not
   redistributed, there is no volatility scaling, and gross exposure never
   exceeds 1 (our choice).
6. Decide at every daily close, with trades executed at the next session's
   close. If no market's long or flat state differs from the previous session,
   return no change; otherwise set all weights to their targets (our choice).

Implementation notes
* The state is computed from the price window alone: the sign of the most recent
  non-zero SMA5 - SMA20. Equal averages (within floating-point noise) keep the
  earlier state. With no non-zero difference in the window, or fewer than 20
  closes, the market is flat.
* Each market's averages use its own non-missing closes.
* The previous session's state is computed the same way with today's row removed.
* First decision: when nothing is held but some market should be long, the
  target weights are set even if no state changed.
* lookback = 80 sessions covers the 20-day average, the previous session and any
  run of tied averages.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 5
SLOW = 20
TIE_TOLERANCE = 1e-10  # relative to SMA20
MARKETS = [
    "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
    "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
]
SLICE = 1.0 / 12.0


def is_long(closes: pd.Series) -> bool:
    """True if the latest strict inequality is SMA5 above SMA20."""
    own = closes.dropna()
    if len(own) < SLOW:
        return False
    fast = own.rolling(FAST).mean()
    slow = own.rolling(SLOW).mean()
    diff = fast - slow
    strict = diff[diff.abs() > TIE_TOLERANCE * slow.abs()]
    return bool(len(strict) > 0 and strict.iloc[-1] > 0.0)


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "D"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = {t: is_long(prices[t]) for t in self.universe}
        previous = {t: is_long(prices[t].iloc[:-1]) for t in self.universe}

        needs_opening = not ctx.holdings and any(today.values())
        if today == previous and not needs_opening:
            return None

        return {t: (SLICE if today[t] else 0.0) for t in self.universe}
