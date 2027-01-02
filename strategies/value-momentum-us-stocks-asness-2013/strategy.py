"""Value and momentum in US stocks: 50/50 rank-weighted long-short combination.

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985.
doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. On the last session of each month t, take the S&P 500 members as of that
   date and drop financial companies and REITs (SIC codes 6000-6999). A stock
   is eligible only if it has both signals below. Both signals are ranked over
   this same set of eligible stocks.
2. Book equity is taken from the latest balance sheet, quarterly or annual, that
   was filed before the decision date and whose fiscal period ended at least 6
   months before it. Periods ending more than 18 months before the decision date
   are too old. Book equity = equity + deferred_tax - preferred, with a missing
   deferred_tax or preferred counted as zero. Stocks with missing equity or with
   book equity of zero or less are excluded.
3. Value signal = book equity divided by the company's most recent market value
   (shares outstanding times price on the decision date). A higher ratio means
   cheaper. Stocks without a positive market value are excluded.
4. Momentum signal = adjusted close at the end of month t-1 divided by the
   adjusted close at the end of month t-12, minus 1. Stocks lacking either price
   are excluded.
5. For each signal separately, rank the eligible stocks in ascending order and
   set each stock's weight proportional to its rank minus the average rank (ties
   share the average rank). Scale so that the positive weights sum to +1 and the
   negative weights sum to -1. Stocks are not weighted by market value.
6. The target weight of each stock is 0.5 times its value-portfolio weight plus
   0.5 times its momentum-portfolio weight. The two are netted stock by stock
   and not rescaled afterwards, so gross exposure is at most 2.
7. Rebalance monthly to the new target weights. Stocks that are no longer
   eligible or no longer members get zero weight.

Implementation notes
* Quarterly and annual records are pooled (the fourth quarter may appear only in
  the annual one). A record counts as a balance sheet if it reports equity. The
  one with the latest period end inside the window is used, and all three book
  equity items come from it. The annual record wins a tie.
* The 6 and 18 months are calendar offsets from the decision date.
* ctx.accounts only holds figures filed before the decision date, and its
  market_cap is the whole company's for each share class.
* A stock with no SIC code is not treated as financial. A stock also needs a
  close on the decision date.
* A month-end price is the last available close of the calendar month. At the
  engine's forced first decision (not a month-end), the current month is t.
* With fewer than 20 eligible stocks, nothing is held.
* The weights are shrunk by one part in a billion so that floating-point
  rounding cannot push gross exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

FINANCIAL_SIC = (6000, 6999)
MIN_AGE_MONTHS = 6
MAX_AGE_MONTHS = 18
MOM_START_MONTHS = 12
MOM_SKIP_MONTHS = 1
MIN_STOCKS = 20
VALUE_SHARE = 0.5
MOMENTUM_SHARE = 0.5
ROUNDING_GUARD = 1.0 - 1e-9


def book_equity(accounts: Accounts, date: pd.Timestamp) -> pd.Series:
    """Book equity from the latest balance sheet that ended 6 to 18 months before ``date``."""

    def pooled(item: str) -> np.ndarray:
        return np.vstack([accounts.annual(item).to_numpy(), accounts.quarterly(item).to_numpy()])

    ends = pooled("period_end")
    equity = pooled("equity").astype(float)
    latest = (date - pd.DateOffset(months=MIN_AGE_MONTHS)).to_datetime64()
    earliest = (date - pd.DateOffset(months=MAX_AGE_MONTHS)).to_datetime64()
    usable = (ends <= latest) & (ends >= earliest) & ~np.isnan(equity)

    order = np.where(usable, ends.astype("int64"), np.iinfo(np.int64).min)
    row = order.argmax(axis=0)
    col = np.arange(ends.shape[1])

    deferred = pooled("deferred_tax").astype(float)[row, col]
    preferred = pooled("preferred").astype(float)[row, col]
    book = (equity[row, col]
            + np.where(np.isnan(deferred), 0.0, deferred)
            - np.where(np.isnan(preferred), 0.0, preferred))
    return pd.Series(np.where(usable[row, col], book, np.nan), index=list(accounts.tickers))


def rank_weights(signal: pd.Series) -> pd.Series:
    """Rank-minus-average-rank weights: longs sum to +1, shorts to -1."""
    ranks = signal.rank(method="average")
    demeaned = ranks - ranks.mean()
    long_sum = float(demeaned[demeaned > 0.0].sum())
    if long_sum <= 0.0:
        return demeaned * 0.0
    return demeaned / long_sum


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        members = list(accounts.tickers)
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) <= MOM_START_MONTHS or not members:
            return {}

        recent = month_end.iloc[-1 - MOM_SKIP_MONTHS].reindex(members)
        old = month_end.iloc[-1 - MOM_START_MONTHS].reindex(members)
        momentum = recent / old.where(old > 0.0) - 1.0

        book = book_equity(accounts, ctx.date)
        market_cap = accounts.market_cap.reindex(members)
        value = book.where(book > 0.0) / market_cap.where(market_cap > 0.0)

        financial = accounts.industry.reindex(members).between(*FINANCIAL_SIC)
        priced = prices.iloc[-1].reindex(members).notna()

        signals = pd.DataFrame({"value": value, "momentum": momentum})
        signals = signals[priced & ~financial]
        signals = signals.replace([np.inf, -np.inf], np.nan).dropna().sort_index()
        if len(signals) < MIN_STOCKS:
            return {}

        combined = (VALUE_SHARE * rank_weights(signals["value"])
                    + MOMENTUM_SHARE * rank_weights(signals["momentum"])) * ROUNDING_GUARD
        return {ticker: float(weight) for ticker, weight in combined.items() if weight != 0.0}
