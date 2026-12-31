"""Long-or-cash SMA(5) timing with a 25% fixed fraction on global equity ETFs.

Paper: Scholz, P. (2012), "Size matters! How position sizing determines risk
and return of technical timing strategies", CPQF Working Paper Series No. 31,
Frankfurt School of Finance & Management.
https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf

Rules (meta.json "rules"):
1. Markets: 32 country and regional equity ETFs proxying the paper's equity
   indices. Each market is a separate trading system with its own budget of
   1/32 of NAV.
2. Every session t, for each market, compute SMA5 as the plain average of the 5
   daily closes before t, excluding the close of t.
3. If the close of t is greater than or equal to SMA5, the market's state is
   long. The position is opened if it was not already held.
4. If the close of t is below SMA5, close the whole position and keep that
   market's budget in cash, which earns nothing. Short positions are never
   taken.
5. On entry, stake 25% of the market's budget, a target weight of 0.25/32 of
   NAV.
6. While a market stays long, do not resize the trade: the holding keeps the
   number of units bought at entry. Its target weight is
   (1/32) x 0.25 g / (0.75 + 0.25 g), where g is the current close divided by
   the entry price. If no market changes state on a session, return no change.
7. Use no stop-loss, volatility scaling or any other filter.

Implementation notes
* A market changes state when it is long but not held (entry), or held but no
  longer long (exit). Without any change, `weights` returns None.
* On a session with a change, the full weight vector is returned, with markets
  that stay long at the formula weight of rule 6. The formula treats each
  budget as an equal share of NAV, so the engine may make small trades in held
  markets to reach it.
* g is 1 if a held market has no entry price.
* A market without a close at t and on each of the 5 sessions before it is not
  long and gets weight 0. Its budget stays unused (budgets remain 1/32).
* lookback = 6 sessions: the close of t and the 5 closes before it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 5
FRACTION = 0.25
MARKETS = [
    "ARGT", "EWA", "EWO", "EWK", "EWZ", "EWC", "FXI", "FEZ",
    "EWQ", "EWG", "GREK", "EWH", "INDY", "EIDO", "EWI", "EWJ",
    "EWW", "EWN", "EPU", "EPHE", "EPOL", "KSA", "EWS", "EZA",
    "EWY", "EWP", "EWD", "EWL", "THD", "TUR", "EWU", "SPY",
]
BUDGET = 1.0 / len(MARKETS)


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "D"
    lookback = SMA_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target: dict[str, float] = {}
        changed = False
        for ticker in self.universe:
            window = prices[ticker].iloc[-(SMA_DAYS + 1):]
            is_long = False
            if len(window) == SMA_DAYS + 1 and bool(window.notna().all()):
                sma = float(window.iloc[:-1].mean())
                is_long = bool(window.iloc[-1] >= sma)

            held = ticker in ctx.holdings
            if is_long != held:
                changed = True

            if not is_long:
                target[ticker] = 0.0
            elif not held:
                target[ticker] = FRACTION * BUDGET
            else:
                growth = self._growth(ticker, float(window.iloc[-1]), ctx)
                stake = FRACTION * growth
                target[ticker] = BUDGET * stake / (1.0 - FRACTION + stake)

        return target if changed else None

    @staticmethod
    def _growth(ticker: str, close: float, ctx: Context) -> float:
        """Current close divided by the entry price (1 if there is none)."""
        entry = ctx.entry_price.get(ticker)
        if entry is None or not np.isfinite(entry) or entry <= 0.0:
            return 1.0
        return close / float(entry)
