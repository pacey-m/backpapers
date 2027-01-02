"""Value and momentum as a system (US stocks, 50/50 long-short).

Paper: Asness, C. S. (2011), "Momentum in Japan: The Exception that Proves the
Rule", The Journal of Portfolio Management 37(4). doi:10.3905/jpm.2011.37.4.067

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members of that date and
   drop financial companies and REITs (SIC codes 6000-6999).
2. Momentum is the total return from the last close of the month 12 months before
   the decision month to the last close of the month before the decision month
   (adjusted close at month-end t-1 divided by that at t-12, minus 1).
3. Value is book equity divided by current market value at the decision date.
   Book equity is shareholders' equity minus preferred stock (zero if missing)
   from the latest fiscal year whose period ended at least 6 months before the
   decision date. No value signal if equity is missing, book equity is zero or
   negative, market value is missing, or that fiscal year ended more than 18
   months before the decision date.
4. Only stocks with both a momentum and a value signal are eligible.
5. Separately for value and momentum, rank the eligible stocks and split them
   into three groups with equal numbers of stocks (each outer group holds the
   integer part of N/3). Within a group, weight by market value.
6. Each factor is a dollar-neutral spread: long the highest third (weights sum
   to +1), short the lowest third (weights sum to -1).
7. The portfolio is 50% of the value spread plus 50% of the momentum spread,
   reset every month. Opposite positions net out; gross exposure is at most 2,
   net exposure zero. Stocks in neither outer group get weight zero.
8. Signals use the month-end close and trades are made at the next session's
   close. Positions are held until the next monthly rebalance.

Implementation notes
* Month-end prices are the last available close of each calendar month in the
  window. A stock without a price at t-1, at t-12 or on the decision date is not
  eligible.
* "At least 6 months before" means period_end <= decision date minus 6 calendar
  months; "more than 18 months" means period_end < decision date minus 18 months.
* A missing SIC code does not exclude a stock.
* Market value is used as supplied (the whole company for each share class),
  both in book-to-market and for value weighting.
* Ties in a signal are broken by ticker.
* With fewer than 30 eligible stocks the portfolio holds nothing.
* The engine's forced initial decision (not a month-end) applies the same rules,
  with the calendar month of that date as the decision month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
BOOK_LAG_MONTHS = 6
BOOK_STALE_MONTHS = 18
FINANCIAL_SIC = (6000, 6999)
GROUPS = 3
MIN_ELIGIBLE = 30
SLEEVE = 0.5
MAX_GROSS = 2.0


def _book_equity(accounts: Accounts, date: pd.Timestamp) -> pd.Series:
    """Equity minus preferred from the latest fiscal year that is old enough, but not stale."""
    ends = accounts.annual("period_end")
    end_values = ends.to_numpy()
    newest_allowed = (date - pd.DateOffset(months=BOOK_LAG_MONTHS)).to_datetime64()
    oldest_allowed = (date - pd.DateOffset(months=BOOK_STALE_MONTHS)).to_datetime64()
    old_enough = end_values <= newest_allowed
    # Rows run from the latest fiscal year backwards: take the first that is old enough.
    row = old_enough.argmax(axis=0)
    col = np.arange(end_values.shape[1])
    usable = old_enough[row, col] & (end_values[row, col] >= oldest_allowed)
    equity = accounts.annual("equity").to_numpy(dtype=float)[row, col]
    preferred = accounts.annual("preferred").to_numpy(dtype=float)[row, col]
    book = equity - np.where(np.isnan(preferred), 0.0, preferred)
    return pd.Series(np.where(usable, book, np.nan), index=ends.columns)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        monthly = prices.groupby(months).last()
        start = months[-1] - FORMATION_MONTHS
        end = months[-1] - SKIP_MONTHS
        if start not in monthly.index or end not in monthly.index:
            return {}
        momentum = monthly.loc[end] / monthly.loc[start] - 1.0

        accounts = ctx.accounts
        names = prices.columns
        cap = accounts.market_cap.reindex(names).astype(float)
        cap = cap.where(cap > 0.0)
        book = _book_equity(accounts, ctx.date).reindex(names)
        value = book.where(book > 0.0) / cap
        sic = pd.to_numeric(accounts.industry.reindex(names), errors="coerce").astype(float)

        table = pd.DataFrame({"value": value, "momentum": momentum, "cap": cap})
        table = table.replace([np.inf, -np.inf], np.nan)
        eligible = table.notna().all(axis=1) & prices.iloc[-1].notna() & ~sic.between(*FINANCIAL_SIC)
        table = table.loc[eligible].sort_index()
        if len(table) < MIN_ELIGIBLE:
            return {}

        size = len(table) // GROUPS
        total = pd.Series(0.0, index=table.index)
        for signal in ("value", "momentum"):
            order = table[signal].sort_values(kind="mergesort").index
            for members, side in ((order[-size:], 1.0), (order[:size], -1.0)):
                group_cap = table.loc[members, "cap"]
                total.loc[members] += side * SLEEVE * group_cap / group_cap.sum()

        gross = float(total.abs().sum())
        if gross > MAX_GROSS:
            total = total * (MAX_GROSS / gross * (1.0 - 1e-12))
        return {ticker: float(weight) for ticker, weight in total.items() if weight != 0.0}
