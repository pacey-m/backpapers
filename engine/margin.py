"""What a broker lets a small US account hold: how much of the account a portfolio ties up.

The rules of the broker that allows the most without a six-figure account (Interactive Brokers,
Reg T margin account, looked up 2026-12-26; Alpaca asks 30% for long positions too):

* **When it trades**, half of every position must be the account's own money, so positions may add
  up to 200% of it. That is config.MAX_GROSS_LEVERAGE, checked on every decision (bt.check_weights).
* **After that** prices may move the positions past 200%. The broker steps in, by selling without
  asking, only once the account is worth less than MAINTENANCE_LONG of what it holds plus
  MAINTENANCE_SHORT of what it is short: about 400% long only, 333% short only.

Both are the least a broker asks: it wants more for risky stocks and leveraged funds. Futures and
currencies need less, so for them this is cautious. Portfolio margin allows more, from $110,000.

The numbers live here and not in config.py because no backtest depends on them: a setting there
reruns the library (library._engine_fingerprint).
"""
from __future__ import annotations

import pandas as pd

MAINTENANCE_LONG = 0.25
MAINTENANCE_SHORT = 0.30


def used(holdings: pd.DataFrame) -> pd.Series:
    """The share of the account each day's holdings (weights, dates x tickers) tie up: above 1 the
    broker would sell."""
    return MAINTENANCE_LONG * holdings.clip(lower=0.0).sum(axis=1) + MAINTENANCE_SHORT * (-holdings).clip(lower=0.0).sum(axis=1)
