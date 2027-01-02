"""Value OR momentum OR short-term reversal Boolean rule.

Paper: Wang, Z., Rachev, S. T. and Fabozzi, F. J. (2026), "The Logic of Factor
Portfolios: Boolean Rules, Interactions, and Trading Costs". arXiv:2611.09834

Rules (meta.json "rules"):
1. On the last session of each month t, take the S&P 500 members on that date and
   drop financial firms (SIC codes 6000-6999). Keep one security per company, the
   one with the largest market value. A stock is eligible only if all twelve of
   the paper's signals are available (the rules below); the universe is rebuilt
   every month.
2. Book-to-market (used in the trading rule): take the latest annual report filed
   before the decision date whose fiscal year ended at least six months and at
   most 548 days before it. Book equity = equity (if missing, assets minus
   liabilities minus minority_interest, our choice) + deferred_tax (0 if missing)
   - preferred (0 if missing). Nonpositive book equity counts as missing. Divide
   by the market value at the end of month t (our choice of market value date).
   A higher ratio is favourable.
3. Momentum (used in the trading rule): adjusted close at the end of month t-1
   divided by the adjusted close at the end of month t-12, minus 1, so the latest
   month is skipped (our reading of the paper's month t-12 to t-1). A higher
   return is favourable.
4. Short-term reversal (used in the trading rule): the return during month t, from
   the month-end close of t-1 to the month-end close of t. A lower return is
   favourable.
5. Price-based eligibility: besides momentum and reversal, the stock needs a
   market value (size signal), daily returns within month t (volatility signal),
   at least 24 monthly returns (beta) and at least 36 monthly returns (long-term
   reversal, measured from up to 60 months back to 12 months back). In practice,
   require a month-end close for each of the months t-36 through t (our reading
   of the 36-month minimum).
6. Accounting-based eligibility, using the same latest annual report and the one
   for the fiscal year before it. Gross profitability: positive assets and either
   gross_profit or revenue (our choice). Return on equity: net_income and
   positive book equity. Asset growth: assets in both years. Sales growth:
   positive revenue in both years (one-year growth, our choice). Net share
   issuance: shares (or shares_basic if missing) in both years (our choice).
   These five signals and the four price-based ones in the previous rule only
   decide eligibility; their values do not affect positions.
7. Among eligible stocks, rank book-to-market, momentum and short-term reversal
   so that the favourable side ranks high (average ranks for ties) and divide
   each rank by the number of eligible stocks N. A signal's literal is 1 if this
   rank u is strictly greater than 0.5, and 0 otherwise.
8. The rule value f is 1 for a stock if at least one of the three literals
   (book-to-market, momentum, short-term reversal) is 1, and 0 only if all three
   are 0.
9. Base weight omega_i = min(market value_i, cap) divided by the sum of
   min(market value, cap) over eligible stocks. The cap is the 25th percentile of
   eligible stocks' market values that month (our choice, a stand-in for the
   paper's 80th NYSE percentile).
10. Target weight of stock i = omega_i * (f_i - fbar), where fbar is the sum of
    omega_i * f_i over eligible stocks. This is long the stocks that pass the
    rule and short those that fail all three screens, with weights summing to
    zero. Do not rescale: gross exposure equals 2 * fbar * (1 - fbar), typically
    around 0.2 of NAV, and the rest stays in cash.
11. Rebalance monthly and hold the positions over the following month. Stocks
    that are no longer eligible get weight 0.

Implementation notes
* A month-end close is the close on the last session of the calendar month, with
  no forward-filling. The decision date's close is month t's close (also at the
  engine's forced first decision, which need not be a month-end).
* "At least six months": the fiscal period end is on or before the decision date
  minus 6 calendar months. The previous annual report is the one whose period end
  is 300 to 430 days before that of the latest one.
* A missing minority_interest counts as 0 in the book equity fallback.
* "Daily returns within month t": at least two, the fewest that give a
  volatility.
* A stock with no SIC code is kept.
* Share classes of one company are recognised by identical filed accounts (period
  end, filing day, assets, net income, revenue). The eligible one with the
  largest market value is kept (ties: first ticker alphabetically).
* If no stock is eligible, or every stock has the same rule value, nothing is held.
* lookback = 800 sessions covers the 37 month-ends t-36 through t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

HISTORY_MONTHS = 36
MOMENTUM_MONTHS = 12
MIN_DAILY_RETURNS = 2
REPORT_LAG_MONTHS = 6
REPORT_MAX_AGE_DAYS = 548
PREVIOUS_MIN_DAYS = 300
PREVIOUS_MAX_DAYS = 430
FINANCIAL_SIC_LOW = 6000
FINANCIAL_SIC_HIGH = 6999
RANK_THRESHOLD = 0.5
CAP_QUANTILE = 0.25


def annual_reports(acc: Accounts, date: pd.Timestamp) -> pd.DataFrame:
    """The latest usable annual report and the one before it, one row per ticker."""
    names = pd.Index(acc.tickers)
    period_end = acc.annual("period_end").to_numpy()
    filed = acc.annual("filed").to_numpy()
    columns = np.arange(len(names))

    newest = np.datetime64(date - pd.DateOffset(months=REPORT_LAG_MONTHS))
    oldest = np.datetime64(date - pd.Timedelta(days=REPORT_MAX_AGE_DAYS))
    usable = (period_end <= newest) & (period_end >= oldest)
    has_current = usable.any(axis=0)
    current = usable.argmax(axis=0)

    gap = period_end[current, columns] - period_end
    before = (gap >= np.timedelta64(PREVIOUS_MIN_DAYS, "D")) & (gap <= np.timedelta64(PREVIOUS_MAX_DAYS, "D"))
    has_previous = has_current & before.any(axis=0)
    previous = before.argmax(axis=0)

    def pick(item: str, rows: np.ndarray, found: np.ndarray) -> pd.Series:
        values = acc.annual(item).to_numpy(dtype=float)[rows, columns]
        return pd.Series(np.where(found, values, np.nan), index=names)

    table = pd.DataFrame(index=names)
    table["period_end"] = period_end[current, columns]
    table["filed"] = filed[current, columns]
    for item in ("equity", "assets", "liabilities", "minority_interest", "deferred_tax", "preferred",
                 "gross_profit", "revenue", "net_income", "shares", "shares_basic"):
        table[item] = pick(item, current, has_current)
    for item in ("assets", "revenue", "shares", "shares_basic"):
        table[f"previous_{item}"] = pick(item, previous, has_previous)
    return table


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 800

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        acc = ctx.accounts
        month = prices.index.to_period("M")
        month_end = prices[~month.duplicated(keep="last")]
        if acc is None or len(month_end) < HISTORY_MONTHS + 1:
            return {}

        # Price-based signals and eligibility.
        closes = month_end.iloc[-(HISTORY_MONTHS + 1):]
        momentum = closes.iloc[-2] / closes.iloc[-(MOMENTUM_MONTHS + 1)] - 1.0
        month_return = closes.iloc[-1] / closes.iloc[-2] - 1.0
        daily = prices / prices.shift(1) - 1.0
        has_history = (closes > 0.0).all()
        has_daily = daily[month == month[-1]].count() >= MIN_DAILY_RETURNS

        # Accounting signals and eligibility.
        table = annual_reports(acc, ctx.date)
        names = table.index
        market_value = acc.market_cap.reindex(names).astype(float)
        sic = pd.to_numeric(acc.industry.reindex(names), errors="coerce")

        equity = table["equity"].fillna(
            table["assets"] - table["liabilities"] - table["minority_interest"].fillna(0.0))
        book = equity + table["deferred_tax"].fillna(0.0) - table["preferred"].fillna(0.0)
        book = book.where(book > 0.0)
        shares = table["shares"].fillna(table["shares_basic"])
        previous_shares = table["previous_shares"].fillna(table["previous_shares_basic"])

        table["market_value"] = market_value
        table["book_to_market"] = book / market_value.where(market_value > 0.0)
        table["momentum"] = momentum.reindex(names)
        table["reversal"] = month_return.reindex(names)

        eligible = (
            ~sic.between(FINANCIAL_SIC_LOW, FINANCIAL_SIC_HIGH)
            & has_history.reindex(names, fill_value=False)
            & has_daily.reindex(names, fill_value=False)
            & (market_value > 0.0)
            & table["book_to_market"].notna()
            & table["momentum"].notna()
            & table["reversal"].notna()
            & (table["assets"] > 0.0)
            & (table["gross_profit"].notna() | table["revenue"].notna())
            & table["net_income"].notna()
            & (table["previous_assets"] > 0.0)
            & (table["revenue"] > 0.0)
            & (table["previous_revenue"] > 0.0)
            & (shares > 0.0)
            & (previous_shares > 0.0)
        )

        # One security per company: the share class with the largest market value.
        stocks = table[eligible].sort_index().sort_values("market_value", ascending=False, kind="stable")
        stocks = stocks.drop_duplicates(subset=["period_end", "filed", "assets", "net_income", "revenue"])
        stocks = stocks.sort_index()
        count = len(stocks)
        if count == 0:
            return {}

        # Literals: ranks oriented so that the favourable side is high.
        value = stocks["book_to_market"].rank() / count > RANK_THRESHOLD
        winner = stocks["momentum"].rank() / count > RANK_THRESHOLD
        loser = (-stocks["reversal"]).rank() / count > RANK_THRESHOLD
        passes = value | winner | loser
        if passes.all() or not passes.any():
            return {}

        cap = float(stocks["market_value"].quantile(CAP_QUANTILE))
        capped = stocks["market_value"].clip(upper=cap)
        omega = capped / capped.sum()
        rule = passes.astype(float)
        fbar = float((omega * rule).sum())
        target = omega * (rule - fbar)
        return {ticker: float(weight) for ticker, weight in target.items()}
