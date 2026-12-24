"""What trading and holding cost: the one place both simulators (engine/backtest.py and
engine/intraday.py) ask.

    costs = costs.of(market, columns)
    costs.trading(change)       a trade, as a fraction of the account
    costs.rolling(i, h)         futures: moving the position to the next contract at the close of row i
    costs.overnight(i, h)       return of holding ``h`` from the close of row i-1 to row i, besides prices

Every instrument has its own numbers, and every calendar its own settings (config.CALENDARS):

* **A trade** costs half the instrument's bid-ask spread plus a flat ``cost_bps`` for commission and
  slippage, per unit of traded value. Spreads of stocks and ETFs are measured from real quotes
  (engine/download.py: spreads), those of currencies and futures are tables in config.py. An
  instrument without a measurement gets the calendar's cautious ``half_spread_bps``.
* **A short position** pays ``short_borrow_bps`` a year (config.HARD_TO_BORROW_BPS for funds that
  are expensive to borrow).
* **Borrowed cash** (weights above 100%) pays the cash rate plus ``borrow_spread_bps`` a year. Idle
  cash earns nothing (owner's decision). Currency and futures positions need no cash.
* **Currencies** earn the rollover and pay ``financing_spread_bps`` on every open position.

:func:`funding` is what the cash tied up in a strategy could have earned instead. It is not a cost
and is never subtracted from a return; metrics.py uses it for "Sharpe above cash" and alpha.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from engine import config


@dataclass
class Costs:
    """Rates per session, as fractions, in the order of ``columns``."""

    trade: np.ndarray      # (m,) per unit traded
    short: np.ndarray      # (m,) on short positions
    hold: float            # on every position, long or short
    borrow: np.ndarray     # (n,) on borrowed cash
    carry: np.ndarray      # (n, m) earned from the close of a row to the next
    rolls: np.ndarray      # (n, m) True where a future moves to its next contract

    def trading(self, change: np.ndarray) -> float:
        """Cost of changing the weights by ``change``."""
        return float(self.trade @ np.abs(change))

    def rolled(self, i: int, h: np.ndarray) -> np.ndarray:
        """What rolling ``h`` at the close of row ``i`` trades: the old contract and the new one."""
        return 2.0 * np.abs(h) * self.rolls[i]

    def overnight(self, i: int, h: np.ndarray) -> float:
        """Carry earned minus fees paid on ``h``, held from the close of row ``i - 1`` to row ``i``."""
        return float(h @ self.carry[i - 1] - self.short @ np.maximum(-h, 0.0) - self.hold * np.abs(h).sum()
                     - self.borrow[i] * max(h.sum() - 1.0, 0.0))


def half_spreads(market, columns: list[str]) -> np.ndarray:
    """Half the bid-ask spread of each ticker, in bps."""
    return np.array([market.spreads.get(t, market.spec["half_spread_bps"]) for t in columns], dtype=float)


def of(market, columns: list[str], flat_bps: float | None = None) -> Costs:
    """The costs of trading ``columns`` on ``market``. ``flat_bps`` replaces the cost of every trade
    (tests and what-if runs)."""
    spec, per, index = market.spec, market.periods_per_year, market.prices.index
    shape = (len(index), len(columns))
    trade = spec["cost_bps"] + half_spreads(market, columns) if flat_bps is None else np.full(len(columns), float(flat_bps))
    short = [max(spec["short_borrow_bps"], config.HARD_TO_BORROW_BPS if t in config.HARD_TO_BORROW else 0.0) for t in columns]
    borrow = spec["borrow_spread_bps"] / 1e4 / per + market.rf.to_numpy(float) * spec["borrow_at_cash_rate"]
    carry = (market.carry.reindex(columns=columns).fillna(0.0).to_numpy(float) / per
             if spec["credit_carry"] and market.carry is not None else np.zeros(shape))
    rolls = (market.rolls.reindex(columns=columns, fill_value=False).to_numpy(bool)
             if market.rolls is not None else np.zeros(shape, dtype=bool))
    return Costs(np.asarray(trade) / 1e4, np.array(short, dtype=float) / 1e4 / per, spec["financing_spread_bps"] / 1e4 / per,
                 borrow * spec["needs_cash"], carry, rolls)


def funding(market, invested: pd.Series) -> pd.Series:
    """What the cash in a strategy's positions could have earned each session.

    ``invested`` is the sum of the weights at each close. A return minus this is the return above
    cash, as papers report it: idle cash would have earned the same rate, so only invested cash
    counts, and cash borrowed beyond 100% has already paid its interest. Zero for currencies and
    futures, whose returns are above cash to begin with.
    """
    held = invested.shift(1).fillna(0.0).clip(upper=1.0) * market.spec["needs_cash"]
    return (market.rf.reindex(invested.index).fillna(0.0) * held).rename("funding")
