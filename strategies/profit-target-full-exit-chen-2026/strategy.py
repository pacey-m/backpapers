"""Sell everything at +30%, rebuy after a 20% drawdown (Taiwan and semiconductor ETFs).

Paper: Chen, Cheng-An (2026), "Decoupling Take-Profit, Reset Rules, and
Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging", Zenodo.
doi:10.5281/zenodo.25409579

Rules (meta.json "rules"):
1. The portfolio has two sleeves of 50% of NAV each, EWT and SOXX. Each sleeve
   keeps its own virtual savings account on its own price, holding shares and
   cash. The sleeve's target weight is 0.5 x share value / (share value +
   virtual cash), where share value = shares x close.
2. Each virtual account runs from the first available session (2015), with no
   shares and no cash before its first deposit (the sleeve counts as fully
   invested until then). At the start of every session, virtual cash grows by the
   daily rate (1.015)^(1/252) - 1, that is 1.5% a year.
3. Monthly deposit: on the first session on or after the 15th of each month,
   deposit a fixed 1 unit and buy shares with it at that close after a 0.0855%
   commission (shares added = 1 / (close x 1.000855), cost basis rises by 1).
   This happens every month, including while money from an earlier sale is still
   waiting in cash.
4. Profit target, checked at every daily close whenever the account holds shares,
   after any deposit: gain = shares x close / cost basis - 1. If gain >= 30%,
   sell all shares: virtual cash increases by shares x close x (1 - 0.001855),
   and shares and cost basis are reset to zero. The same test applies to shares
   bought by later deposits while earlier proceeds are still in cash.
5. Buyback, checked at every daily close while virtual cash is above zero:
   drawdown = close / highest close of the last 252 sessions including today - 1
   (use the sessions available if fewer). If drawdown <= -20%, invest all virtual
   cash at that close (shares added = cash / (close x 1.000855), cost basis rises
   by the cash spent, virtual cash becomes zero). Investing all of it at once is
   our choice.
6. Stale-drawdown guard: if the drawdown is already -20% or worse on the day of a
   sale, the buyback is blocked until the drawdown has first closed above -20%;
   after that the normal buyback test applies (the exact form of the guard is our
   choice).
7. There is no cooldown, no cap on cash and no other stop or filter. A sleeve
   makes at most one sale or buyback per session (never both on the same day).
   Signals use the day's close and orders trade at the next session's close.
8. Return new target weights for both sleeves (rule 1) on the first decision and
   on any day when, in at least one sleeve, there is a sale, a buyback, or a
   monthly deposit made while virtual cash is above zero. On all other days
   return no change (our choice). The paper reports an average cash weight of
   about 30% for this version across its six ETFs.

Implementation notes
* Both virtual accounts are rebuilt from the first price on every call
  (expanding = True), so no state is kept between calls.
* Order within a session: interest on cash, deposit, clear the guard if the
  drawdown is above -20%, then either a sale or (failing that) a buyback.
* The first decision is recognised by empty ctx.holdings. Holdings can also be
  empty when both sleeves are all cash; the targets are then zero, so sending
  them again trades nothing.
* Profit target and drawdown are checked on daily closes only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVE = 0.5
CASH_GROWTH = 1.015 ** (1.0 / 252.0)
DEPOSIT = 1.0
DEPOSIT_DAY = 15
BUY_COST = 1.000855
SELL_PROCEEDS = 1.0 - 0.001855
PROFIT_TARGET = 0.30
DRAWDOWN_TRIGGER = -0.20
HIGH_WINDOW = 252


def deposit_days(index: pd.DatetimeIndex) -> np.ndarray:
    """True on the first session on or after the 15th of each month."""
    late = index.day.to_numpy() >= DEPOSIT_DAY
    month = index.year.to_numpy() * 12 + index.month.to_numpy()
    already = np.zeros(len(index), dtype=bool)
    already[1:] = late[:-1] & (month[1:] == month[:-1])
    return late & ~already


def run_account(close: pd.Series, due: np.ndarray) -> tuple[float, bool]:
    """Replay one virtual account.

    Returns the invested fraction at the last close and whether the last session
    had a sale, a buyback or a deposit while cash was waiting.
    """
    drawdown = close / close.rolling(HIGH_WINDOW, min_periods=1).max() - 1.0
    shares = basis = cash = 0.0
    blocked = False
    event = False
    for price, fall, deposit in zip(close.tolist(), drawdown.tolist(), due.tolist()):
        event = False
        cash *= CASH_GROWTH
        if deposit:
            shares += DEPOSIT / (price * BUY_COST)
            basis += DEPOSIT
            event = cash > 0.0
        if blocked and fall > DRAWDOWN_TRIGGER:
            blocked = False
        if shares > 0.0 and shares * price / basis - 1.0 >= PROFIT_TARGET:
            cash += shares * price * SELL_PROCEEDS
            shares = basis = 0.0
            blocked = fall <= DRAWDOWN_TRIGGER
            event = True
        elif cash > 0.0 and not blocked and fall <= DRAWDOWN_TRIGGER:
            shares += cash / (price * BUY_COST)
            basis += cash
            cash = 0.0
            event = True

    value = shares * float(close.iloc[-1])
    total = value + cash
    invested = value / total if total > 0.0 else 1.0
    return invested, event


class Strategy(BaseStrategy):
    universe = ["EWT", "SOXX"]
    rebalance = "D"
    lookback = HIGH_WINDOW
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        due = deposit_days(prices.index)
        targets: dict[str, float] = {}
        any_event = False
        for ticker in self.universe:
            invested, event = run_account(prices[ticker], due)
            targets[ticker] = float(SLEEVE * invested)
            any_event = any_event or event
        if ctx.holdings and not any_event:
            return None
        return targets
