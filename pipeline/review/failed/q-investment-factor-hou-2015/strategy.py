"""q-factor investment factor: low minus high asset growth.

Paper: Hou, K., Xue, C. and Zhang, L. (2015), "Digesting Anomalies: An
Investment Approach", Review of Financial Studies 28(3), 650-705.
doi:10.1093/rfs/hhu068

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date.
   Exclude financial companies (SIC code 6000-6999) and companies whose latest
   filed quarterly book equity is zero or negative.
2. Book equity of a fiscal quarter is stockholders' equity (equity), or total
   assets minus total liabilities if equity is missing, plus deferred_tax (0 if
   missing), minus preferred (0 if missing).
3. Annual sort year: t is the year of the latest June month-end at or before the
   decision date. The June sorts of year t apply from the decision at the end of
   June t through the decision at the end of May t+1.
4. Investment-to-assets is total assets at the end of the fiscal year ending in
   calendar year t-1, divided by total assets one fiscal year earlier, minus 1.
   Skip a stock if either figure is missing or the earlier one is not positive.
5. Size is market equity at the end of June of year t: today's market value
   times the adjusted close on the last June session divided by today's adjusted
   close (our choice of reconstruction). Stocks at or below the median of the
   eligible stocks are small, the rest big.
6. Split the eligible stocks on investment-to-assets into low (at or below the
   30th percentile), middle, and high (above the 70th percentile), with
   breakpoints from the eligible S&P 500 members.
7. ROE is recomputed every month from the latest fiscal quarter filed before the
   decision date: income_before_extraordinary of that quarter divided by book
   equity one quarter earlier, which must be positive. Skip the stock if that
   quarter ended more than 6 months before the decision date (our choice).
8. Each month, independently of the other sorts, split stocks on ROE into low
   (at or below the 30th percentile), middle, and high (above the 70th
   percentile).
9. Intersect the 2 size, 3 investment and 3 ROE groups into 18 portfolios, using
   only stocks with all three measures. Within each portfolio, weight stocks by
   their market value on the decision date, and rebalance monthly.
10. Go long the six low-investment portfolios (2 size by 3 ROE groups) at 1/6 of
    NAV each, and short the six high-investment portfolios at 1/6 of NAV each
    (100% long, 100% short). The middle investment group is not held. If a
    portfolio is empty, split its side's 100% equally over the non-empty ones
    (our choice).

Implementation notes
* All breakpoints (size median, investment and ROE percentiles) are computed
  over the eligible stocks that have all three measures and a positive market
  value.
* The fiscal year "ending in calendar year t-1" is the latest annual period
  whose period_end falls in that year; "one fiscal year earlier" is the annual
  row immediately before it.
* The June price is the last available adjusted close on or before 30 June of
  year t. At the June month-end decision this is today's close.
* A company is excluded by rule 1 only if its SIC code is in 6000-6999 or its
  latest book equity is known to be zero or negative; a missing SIC code or a
  missing latest book equity does not exclude it.
* Each share class is a separate stock carrying the market value reported for it
  by the engine (that of the whole company).
* Each side is normalised to exactly 100%. If either side has no stocks, nothing
  is held.
* The forced first decision (not a month-end) applies the same sorts to the data
  known then.
* lookback = 260 sessions always reaches back to the last June session used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

SIC_FINANCIAL_FIRST = 6000
SIC_FINANCIAL_LAST = 6999
LOW_QUANTILE = 0.30
HIGH_QUANTILE = 0.70
MAX_QUARTER_AGE_MONTHS = 6
JUNE = 6


def _book_equity(accounts: Accounts) -> pd.DataFrame:
    """Quarterly book equity: rows are quarters back, columns are tickers."""
    equity = accounts.quarterly("equity")
    equity = equity.fillna(accounts.quarterly("assets") - accounts.quarterly("liabilities"))
    deferred = accounts.quarterly("deferred_tax").fillna(0.0)
    preferred = accounts.quarterly("preferred").fillna(0.0)
    return equity + deferred - preferred


def _investment_to_assets(accounts: Accounts, sort_year: int) -> pd.Series:
    """Asset growth over the fiscal year ending in calendar year sort_year - 1."""
    end_year = accounts.annual("period_end").apply(lambda column: column.dt.year)
    in_year = end_year == sort_year - 1
    latest = in_year & (in_year.cumsum() == 1)
    assets = accounts.annual("assets")
    current = assets.where(latest).max()
    previous = assets.shift(-1).where(latest).max()
    return current / previous.where(previous > 0.0) - 1.0


def _side_weights(members: pd.DataFrame) -> pd.Series:
    """Value weights within each size-by-ROE portfolio, equal weights across them."""
    groups = members.groupby(["small", "roe_group"])["cap"]
    weights = members["cap"] / groups.transform("sum") / groups.ngroups
    return weights / weights.sum()


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        date = ctx.date
        june_reached = date.month > JUNE or (date.month == JUNE and ctx.is_month_end)
        sort_year = date.year if june_reached else date.year - 1

        to_june = prices.loc[prices.index <= pd.Timestamp(year=sort_year, month=JUNE, day=30)]
        if to_june.empty:
            return {}
        june_price = to_june.ffill().iloc[-1]
        today_price = prices.iloc[-1]

        book = _book_equity(accounts)
        latest_book = book.iloc[0]
        lagged_book = book.iloc[1]

        cap = accounts.market_cap
        size = cap * june_price / today_price.where(today_price > 0.0)

        quarter_end = accounts.quarterly("period_end").iloc[0]
        fresh = quarter_end >= date - pd.DateOffset(months=MAX_QUARTER_AGE_MONTHS)
        income = accounts.quarterly("income_before_extraordinary").iloc[0]
        roe = (income / lagged_book.where(lagged_book > 0.0)).where(fresh)

        table = pd.DataFrame(
            {
                "size": size,
                "ia": _investment_to_assets(accounts, sort_year),
                "roe": roe,
                "cap": cap.where(cap > 0.0),
            },
            index=list(accounts.tickers),
        )
        sic = accounts.industry.astype(float).reindex(table.index)
        financial = sic.between(SIC_FINANCIAL_FIRST, SIC_FINANCIAL_LAST)
        negative_book = latest_book.reindex(table.index) <= 0.0
        table = table.loc[~financial & ~negative_book]
        table = table.replace([np.inf, -np.inf], np.nan).dropna().sort_index()
        if table.empty:
            return {}

        roe_low = table["roe"].quantile(LOW_QUANTILE)
        roe_high = table["roe"].quantile(HIGH_QUANTILE)
        table = table.assign(
            small=table["size"] <= table["size"].median(),
            roe_group=np.where(table["roe"] <= roe_low, 0, np.where(table["roe"] > roe_high, 2, 1)),
        )

        longs = table.loc[table["ia"] <= table["ia"].quantile(LOW_QUANTILE)]
        shorts = table.loc[table["ia"] > table["ia"].quantile(HIGH_QUANTILE)]
        if longs.empty or shorts.empty:
            return {}

        target = {ticker: float(w) for ticker, w in _side_weights(longs).items()}
        target.update({ticker: -float(w) for ticker, w in _side_weights(shorts).items()})
        return target
