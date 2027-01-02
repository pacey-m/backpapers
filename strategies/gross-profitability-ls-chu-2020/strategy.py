"""Gross profitability decile long-short on S&P 500 stocks.

Paper: Chu, Y., Hirshleifer, D. A. and Ma, L. (2020), "The Causal Effect of
Limits to Arbitrage on Asset Pricing Anomalies", The Journal of Finance.
doi:10.1111/jofi.12947

Rules (meta.json "rules"):
1. Decide on the last session of each month. The candidates are the S&P 500
   members on that date that have a closing price. No sector, including
   financials, is excluded.
2. Timing of accounts: in decision months June to December of year Y, use the
   fiscal year that ended in calendar year Y-1; in decision months January to May
   of year Y, use the fiscal year that ended in calendar year Y-2. This way the
   accounts of fiscal years ending in one calendar year drive the holding months
   from July of the next year to June of the year after. Only filings made before
   the decision date are used. If two fiscal year ends fall in the required
   calendar year, take the later one (our choice).
3. Signal: gross profitability = (revenue - cogs) / assets, all from that same
   fiscal year. If revenue or cogs is missing, use the reported gross_profit as
   the numerator (our choice). A stock with no numerator, or with assets missing
   or not positive, is left out.
4. For each remaining stock compute the gross return of the month just ended,
   R = adjusted close on the decision date / adjusted close on the last session
   of the previous month. A stock missing either price is left out.
5. Sort the N remaining stocks by gross profitability and cut them into deciles
   with n = floor(N/10) stocks in each extreme group (our choice). The long leg
   is the n stocks with the highest value and the short leg the n stocks with the
   lowest. Ties are broken by ticker (our choice). If n is zero, hold cash.
6. Weight by gross return: each long stock gets +R divided by the sum of R over
   the long leg, and each short stock gets -R divided by the sum of R over the
   short leg. The long leg totals +100% of NAV and the short leg -100%.
7. Re-sort and reweight every month, trade at the next session's close (our
   choice) and hold until the next monthly rebalance. There are no stops,
   filters or volatility scaling.

Implementation notes
* The fiscal year is chosen per stock by the calendar year of its period end,
  from annual records only. A stock without that year is dropped; no other year
  stands in for it.
* revenue - cogs is used whenever both exist, even if gross_profit is also
  reported. A zero or negative numerator stays in the ranking.
* The previous month-end is the last row of the price window before the decision
  date's calendar month. (On the engine's forced first decision, which is not a
  month-end, the decision date's close is used as the end of the month.)
* N counts the stocks that have both a signal and R. The sort is ascending by
  signal, then ticker: the short leg is the first n and the long leg the last n.
* lookback = 30 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

FIRST_MONTH_OF_NEW_ACCOUNTS = 6
DECILES = 10


def _gross_profitability(accounts: Accounts, year: int) -> pd.Series:
    """Gross profit over assets for the fiscal year that ended in ``year``."""
    period_end = accounts.annual("period_end")
    ends = period_end.to_numpy()
    in_year = (ends >= np.datetime64(f"{year}-01-01")) & (ends < np.datetime64(f"{year + 1}-01-01"))
    # Row of the latest period end inside the year, per stock.
    order = np.where(in_year, ends.astype("int64"), np.iinfo(np.int64).min)
    row = order.argmax(axis=0)
    column = np.arange(ends.shape[1])
    found = in_year.any(axis=0)

    def item(name: str) -> np.ndarray:
        values = accounts.annual(name).to_numpy(dtype=float)
        return np.where(found, values[row, column], np.nan)

    difference = item("revenue") - item("cogs")
    numerator = np.where(np.isfinite(difference), difference, item("gross_profit"))
    assets = item("assets")
    assets = np.where(assets > 0.0, assets, np.nan)
    return pd.Series(numerator / assets, index=period_end.columns)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        earlier = prices.loc[months < months[-1]]
        if ctx.accounts is None or earlier.empty:
            return {}

        gross_return = prices.iloc[-1] / earlier.iloc[-1]
        year = ctx.date.year - 1 if ctx.date.month >= FIRST_MONTH_OF_NEW_ACCOUNTS else ctx.date.year - 2
        signal = _gross_profitability(ctx.accounts, year)

        table = pd.DataFrame({"signal": signal.reindex(prices.columns), "gross_return": gross_return})
        table = table.replace([np.inf, -np.inf], np.nan).dropna()
        count = len(table) // DECILES
        if count == 0:
            return {}

        ranked = table.sort_index().sort_values("signal", kind="mergesort")
        short = ranked["gross_return"].iloc[:count]
        long = ranked["gross_return"].iloc[-count:]

        target = {ticker: float(value) for ticker, value in (long / long.sum()).items()}
        target.update({ticker: float(-value) for ticker, value in (short / short.sum()).items()})
        return target
