"""Variance-managed long-only top-20 momentum.

Paper: Shah, M. (2026), "A Simulation Gate Fails for Variance-Managed Long-Only
Momentum on NSE Data", Zenodo. doi:10.5281/zenodo.25047508

Rules (meta.json "rules"):
1. Decide at the last session of each month using closes up to and including
   that day; trades execute at the next session's close.
2. Eligible stocks are the S&P 500 members on the decision date that, over the
   last 252 sessions, have at least 200 valid daily returns and no daily return
   larger than 40% in absolute value.
3. Rank eligible stocks by 12-1 momentum: the close at the previous month-end
   divided by the close at the month-end 12 months before the decision date,
   minus 1. Select the 20 highest.
4. Trade only the changes in the list. Sell in full every held stock that is no
   longer among the 20. A stock that stays is not traded and keeps its drifted
   weight. The new entrants share equally the total weight freed by the stocks
   sold. When the book is first formed, each of the 20 gets an equal weight.
5. For the volatility estimate, rebuild the unmanaged book (always fully
   invested, no costs) from the price window: same eligibility, ranking and
   trading rule at each past month-end, starting with 20 equal weights at the
   earliest possible month-end. Changes take effect at the close of the first
   session after each month-end, and weights drift in between. sigma_hat is the
   standard deviation of this book's last 126 daily returns up to the decision
   date, times sqrt(252).
6. sigma_star is fixed at 0.268.
7. Target exposure is sigma_star / sigma_hat, limited to 0.25 to 1.
8. The held exposure starts at 1. At each month-end it changes to the target
   only if the target differs from it by at least 0.20, or if the target is 1
   and the held exposure is below 1; otherwise it is kept.
9. When the held exposure does not change, the weights are those of rule 4.
   When it changes, and when the book is first formed, the weights of all 20
   stocks are scaled proportionally to sum to the new held exposure. The rest is
   cash. Long-only.

Implementation notes
* Month-end closes are the closes on the last session of each calendar month.
  The decision date stands for the current month-end (also on the engine's
  forced first decision). A missing momentum endpoint makes a stock ineligible.
* Ties in momentum are broken by ticker. sigma_hat is the sample standard
  deviation. With fewer than 126 book returns the target is 1. A missing return
  counts as 0 in the rebuilt book.
* lookback = 500 sessions (about the most an index universe allows). Historical
  selections are made among the current day's members.
* Retained stocks are returned as None, so they are not traded.
* The held exposure is replayed from the price window. Because the window
  slides, the replay is checked against the actual book: a fully invested book
  (within FULL_TOLERANCE) means a held exposure of 1; if the replay says 1 but
  all 20 slots are held and the book is clearly below full, the actual invested
  weight is used as the held exposure.
* A position the engine closed (delisting) counts as a stock sold. At exposure 1
  its weight is the idle cash; below 1 it is taken as held exposure / 20 per
  empty slot. Gross weight is kept at or below 1.
* With fewer than 20 eligible stocks, each new one gets at most exposure / 20.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TOP_N = 20
MOMENTUM_MONTHS = 12
ELIGIBILITY_SESSIONS = 252
MIN_VALID_RETURNS = 200
MAX_ABS_RETURN = 0.40
VOL_SESSIONS = 126
ANNUALISATION = 252
SIGMA_STAR = 0.268
MIN_EXPOSURE = 0.25
MAX_EXPOSURE = 1.0
CHANGE_BAND = 0.20
EPSILON = 1e-12
FULL_TOLERANCE = 0.03


def _select(returns: np.ndarray, month_close: np.ndarray, month: int, row: int) -> np.ndarray:
    """Column numbers of the top momentum stocks at month-end number ``month`` (row ``row``)."""
    window = returns[max(row - ELIGIBILITY_SESSIONS + 1, 0): row + 1]
    valid = np.sum(~np.isnan(window), axis=0)
    jumped = np.any(np.abs(window) > MAX_ABS_RETURN, axis=0)
    momentum = month_close[month - 1] / month_close[month - MOMENTUM_MONTHS] - 1.0
    eligible = np.flatnonzero((valid >= MIN_VALID_RETURNS) & ~jumped & np.isfinite(momentum))
    order = np.argsort(-momentum[eligible], kind="stable")
    return eligible[order[:TOP_N]]


def _book_returns(returns: np.ndarray, trades: dict[int, np.ndarray], start: int) -> np.ndarray:
    """Daily returns of the unmanaged book, formed at the close of row ``start``."""
    n_rows, n_cols = returns.shape
    book = np.full(n_rows, np.nan)
    values = np.zeros(n_cols)
    cash = 1.0
    nav = 1.0
    for row in range(start, n_rows):
        if row > start:
            values = values * (1.0 + np.nan_to_num(returns[row]))
            new_nav = cash + float(values.sum())
            book[row] = new_nav / nav - 1.0
            nav = new_nav
        if row in trades:
            selected = trades[row]
            chosen = np.zeros(n_cols, dtype=bool)
            chosen[selected] = True
            entrants = selected[values[selected] <= 0.0]
            values = np.where(chosen, values, 0.0)
            if len(entrants) > 0:
                share = max(nav - float(values.sum()), 0.0) / len(entrants)
                if len(selected) < TOP_N:
                    share = min(share, nav / TOP_N)
                values[entrants] = share
            cash = nav - float(values.sum())
    return book


def _target(book: np.ndarray, start: int, row: int) -> float:
    """Target exposure from the book's volatility up to ``row``."""
    if row - start < VOL_SESSIONS:
        return MAX_EXPOSURE
    sigma = float(np.std(book[row - VOL_SESSIONS + 1: row + 1], ddof=1)) * math.sqrt(ANNUALISATION)
    if not sigma > 0.0:
        return MAX_EXPOSURE
    return min(max(SIGMA_STAR / sigma, MIN_EXPOSURE), MAX_EXPOSURE)


def _step(held: float, target: float) -> float:
    """Held exposure after one month-end."""
    far = abs(target - held) >= CHANGE_BAND - EPSILON
    back_to_full = target >= MAX_EXPOSURE and held < MAX_EXPOSURE
    return target if far or back_to_full else held


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        names = sorted(prices.columns)
        close = prices[names].to_numpy(dtype=float)
        n_rows = len(close)
        if n_rows < 2:
            return None

        months = prices.index.to_period("M")
        ends = np.flatnonzero(np.append(np.asarray(months[1:] != months[:-1]), True))
        if len(ends) <= MOMENTUM_MONTHS:
            return None
        month_close = close[ends]
        returns = np.full(close.shape, np.nan)
        returns[1:] = close[1:] / close[:-1] - 1.0

        # Unmanaged book, traded one session after each past month-end.
        past = range(MOMENTUM_MONTHS, len(ends) - 1)
        trades = {
            int(ends[m]) + 1: _select(returns, month_close, m, int(ends[m])) for m in past
        }
        start = int(ends[MOMENTUM_MONTHS]) + 1
        book = _book_returns(returns, trades, start)

        # Replay the held exposure over past month-ends.
        held = MAX_EXPOSURE
        for m in past:
            held = _step(held, _target(book, start, int(ends[m])))

        holdings = dict(ctx.holdings)
        gross = float(sum(holdings.values()))
        if holdings:
            if gross >= MAX_EXPOSURE - FULL_TOLERANCE:
                held = MAX_EXPOSURE
            elif held >= MAX_EXPOSURE and len(holdings) >= TOP_N:
                held = gross

        exposure = _step(held, _target(book, start, n_rows - 1))
        changed = abs(exposure - held) > EPSILON

        current = _select(returns, month_close, len(ends) - 1, n_rows - 1)
        selected = [names[j] for j in current]

        if not holdings:
            return {t: float(exposure / TOP_N) for t in selected}

        retained = [t for t in selected if t in holdings]
        entrants = [t for t in selected if t not in holdings]
        sold = [t for t in holdings if t not in selected]
        if not changed and not entrants and not sold:
            return None

        retained_total = float(sum(holdings[t] for t in retained))
        freed = float(sum(holdings[t] for t in sold))
        empty_slots = len(selected) - len(holdings)
        if empty_slots > 0:
            cash = max(MAX_EXPOSURE - gross, 0.0)
            if held >= MAX_EXPOSURE:
                freed += cash
            else:
                freed += min(cash, empty_slots * held / TOP_N)
        freed = max(min(freed, MAX_EXPOSURE - retained_total), 0.0)
        share = freed / len(entrants) if entrants else 0.0
        few = len(selected) < TOP_N

        if not changed:
            if few:
                share = min(share, exposure / TOP_N)
            target: dict[str, float | None] = {t: None for t in retained}
            target.update({t: float(share) for t in entrants})
            return target

        unscaled = {t: float(holdings[t]) for t in retained}
        unscaled.update({t: float(share) for t in entrants})
        total = sum(unscaled.values())
        if total <= 0.0:
            return {t: float(exposure / TOP_N) for t in selected}
        scaled: dict[str, float | None] = {t: float(w * exposure / total) for t, w in unscaled.items()}
        if few:
            for t in entrants:
                scaled[t] = min(float(unscaled[t] * exposure / total), float(exposure / TOP_N))
        return scaled
