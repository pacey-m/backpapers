"""+30% profit-target full exit with drawdown re-entry (EWT and SOXX sleeves).

Paper: Chen, C.-A. (2026), "Decoupling Take-Profit, Reset Rules, and
Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging", Zenodo
(working paper). doi:10.5281/zenodo.25409579

Rules (meta.json "rules"):
1. The portfolio has two independent sleeves of 50% of NAV each, one for EWT and
   one for SOXX (equal sleeves are our choice). Each sleeve is either fully in
   its ETF or fully in cash, and is evaluated at every daily close.
2. At the first decision date each sleeve buys its ETF (our choice: the paper
   builds the position through monthly purchases).
3. Exit: while a sleeve holds its ETF, if today's close divided by the
   position's entry price, minus 1, is at least +30%, sell the whole position
   and hold cash. The reference cost is the entry price of the current position.
4. Define the drawdown as today's adjusted close divided by the highest adjusted
   close of the last 252 sessions (today included), minus 1.
5. Re-entry: while a sleeve is in cash after a sale, buy the ETF back with the
   whole sleeve (100% redeployment is our choice) when the drawdown is -20% or
   lower.
6. Stale-drawdown guard: the re-entry needs a fresh crossing, meaning today's
   drawdown is -20% or lower and the previous session's drawdown was above -20%.
   A sleeve sold while already 20% or more below its high therefore cannot buy
   back until the drawdown has first recovered above -20% (the exact form of the
   guard is our choice).
7. There is no cooldown, stop-loss, trend filter or other exit: a sale or
   repurchase can follow the previous trade as soon as its condition is met, and
   a losing position is held until it reaches +30%. On days without a signal,
   positions are left unchanged.

Implementation notes
* The strategy keeps no state, so "first decision" is read from the date: the
  engine's first decisions fall just before 2018-01-01 (the out-of-sample start).
  A sleeve not held before that date buys unconditionally. From that date on, a
  sleeve not held has been sold, and buys only on a fresh crossing.
* A purchase is 50% of NAV, capped at the cash not used by the other sleeve
  (the other sleeve counts as zero if it is being sold in the same decision).
  A sleeve's own past gains or losses are not tracked separately.
* A sleeve that does not trade is returned as None, so it keeps its drifted
  weight. On days with no signal at all the result is None.
* Orders fill at the next session's close, before the next decision, so no order
  is still pending when signals are evaluated.
* The profit target is checked on daily closes only.
* Each drawdown uses its own trailing window of up to 252 closes; lookback = 260
  covers both today's and the previous session's.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVE = 0.50
PROFIT_TARGET = 0.30
REENTRY_DRAWDOWN = -0.20
HIGH_WINDOW = 252
INITIAL_BUY_BEFORE = pd.Timestamp("2018-01-01")


def _drawdown(close: pd.Series) -> float:
    """Latest close against the highest close of the trailing window, minus 1."""
    window = close.iloc[-HIGH_WINDOW:]
    return float(window.iloc[-1] / window.max() - 1.0)


def _fresh_crossing(close: pd.Series) -> bool:
    """True if the drawdown reached the re-entry level today but not yesterday."""
    if len(close) < 2:
        return False
    today = _drawdown(close)
    previous = _drawdown(close.iloc[:-1])
    return today <= REENTRY_DRAWDOWN and previous > REENTRY_DRAWDOWN


class Strategy(BaseStrategy):
    universe = ["EWT", "SOXX"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        exits: list[str] = []
        buys: list[str] = []
        for ticker in self.universe:
            close = prices[ticker]
            if ticker in ctx.holdings:
                gain = float(close.iloc[-1]) / ctx.entry_price[ticker] - 1.0
                if gain >= PROFIT_TARGET:
                    exits.append(ticker)
            elif ctx.date < INITIAL_BUY_BEFORE or _fresh_crossing(close):
                buys.append(ticker)

        if not exits and not buys:
            return None

        target: dict[str, float | None] = {ticker: None for ticker in self.universe}
        for ticker in exits:
            target[ticker] = 0.0
        for ticker in buys:
            used = sum(
                weight
                for name, weight in ctx.holdings.items()
                if name != ticker and name not in exits
            )
            target[ticker] = float(min(SLEEVE, max(1.0 - used, 0.0)))
        return target
