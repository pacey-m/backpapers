"""Value plus gross profitability (ValProf), long-short, annual.

Paper: Novy-Marx, R. and Velikov, M. (2016), "A Taxonomy of Anomalies and Their
Trading Costs", Review of Financial Studies 29(1), 104-147. doi:10.1093/rfs/hhv063

Rules (meta.json "rules"):
1. Universe: on the formation date, take the S&P 500 members with a positive
   market value and usable accounts for both signals. Exclude financial firms,
   SIC codes 6000-6999 (the paper states this for its profitability signal;
   applying it to the combined signal is our choice).
2. Timing: form the portfolio once a year at the close of the last session of
   June of year t, using the annual accounts of the fiscal year that ended in
   calendar year t-1. The portfolio then runs from July of year t to June of
   year t+1. If there is no position yet at the first month-end of the
   backtest, form the portfolio that the most recent June formation would have
   given (our choice).
3. Book-to-market: book equity of that fiscal year divided by market value at
   the end of December of year t-1. Book equity is equity plus deferred_tax
   minus preferred, with a missing deferred_tax or preferred counted as zero
   (our choice). Firms with missing equity or non-positive book equity are left
   out (our choice).
4. Gross profitability: gross_profit divided by total assets, both from the
   same fiscal year. If gross_profit is missing, use revenue minus cogs (our
   choice). If it still cannot be computed, or assets are missing or not
   positive, leave the firm out.
5. Combined signal: among the eligible firms, rank book-to-market and gross
   profitability separately in ascending order (the highest value gets the
   highest rank), then add the two ranks for each firm.
6. Portfolios: sort the eligible firms into ten groups on the rank sum, using
   breakpoints from all eligible S&P 500 firms (NYSE breakpoints in the paper).
   Go long the top decile and short the bottom decile.
7. Weights: within each side, weight stocks by their market value at the
   formation date (the end of June). The long side sums to +1.0 and the short
   side to -1.0. Hold these positions without rebalancing until the next June
   formation, so weights drift with prices; at all other month-ends return no
   change.

Implementation notes
* The formation date F is the last session of the most recent June at or before
  the decision date. With no holdings (including the engine's forced first
  decision), the portfolio for that F is built mid-cycle.
* The fiscal year is the latest annual record whose period ends in calendar year
  year(F)-1 and whose figures were filed on or before F. A record last re-filed
  after F counts as not known at F.
* Only the decision-date market value is available, so the value on another
  date d is estimated as market_cap * P(d) / P(decision date), with adjusted
  prices. This is used for the end of December and for F. Stocks with no price
  on any of these dates are dropped.
* A firm with an unknown SIC code is not treated as financial.
* The market value is company-wide for each share class, so only one ticker per
  company is kept (the first alphabetically). Share classes are recognised by
  identical accounts and SIC code.
* Ties within a signal get average ranks. Each side holds floor(N/10) names;
  ties in the rank sum are broken by ticker.
* The engine sells a stock that leaves the index at the next decision, even
  though this strategy returns "no change".
* lookback = 400 sessions reaches back to December of year(F)-1 from any
  decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTH = 6
GROUPS = 10
FINANCIAL_SIC_MIN = 6000
FINANCIAL_SIC_MAX = 6999


def _pick(table: pd.DataFrame, row: np.ndarray) -> np.ndarray:
    """One value per column of ``table``, taken from that column's ``row``."""
    values = table.to_numpy()
    return values[row, np.arange(values.shape[1])]


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        formation_today = ctx.date.month == FORMATION_MONTH and ctx.is_month_end
        if ctx.holdings and not formation_today:
            return None

        past_june = ctx.date.month > FORMATION_MONTH or formation_today
        year = ctx.date.year if past_june else ctx.date.year - 1
        index = prices.index
        june = index[(index.year == year) & (index.month == FORMATION_MONTH)]
        december = index[(index.year == year - 1) & (index.month == 12)]
        if ctx.accounts is None or june.empty or december.empty:
            return None

        firms = self._eligible(prices, ctx, june[-1], december[-1], year - 1)
        count = len(firms) // GROUPS
        if count == 0:
            return {}

        total = firms["bm"].rank(method="average") + firms["gp"].rank(method="average")
        ordered = total.sort_index().sort_values(kind="stable")
        longs = firms.loc[ordered.index[-count:], "me_june"]
        shorts = firms.loc[ordered.index[:count], "me_june"]

        target = {t: float(w) for t, w in (longs / longs.sum()).items()}
        target.update({t: float(-w) for t, w in (shorts / shorts.sum()).items()})
        return target

    def _eligible(
        self,
        prices: pd.DataFrame,
        ctx: Context,
        formation: pd.Timestamp,
        december: pd.Timestamp,
        fiscal_year: int,
    ) -> pd.DataFrame:
        """Eligible firms with their two signals and market value at formation."""
        accounts = ctx.accounts
        tickers = pd.Index(accounts.tickers)

        period_end = accounts.annual("period_end").to_numpy(dtype="datetime64[ns]")
        filed = accounts.annual("filed").to_numpy(dtype="datetime64[ns]")
        end_year = period_end.astype("datetime64[Y]").astype(np.int64) + 1970
        usable = (end_year == fiscal_year) & (filed <= formation.to_datetime64())
        found = usable.any(axis=0)
        row = usable.argmax(axis=0)  # first usable row = the latest such year

        def item(name: str) -> pd.Series:
            return pd.Series(_pick(accounts.annual(name), row), index=tickers, dtype=float)

        equity = item("equity")
        book = equity + item("deferred_tax").fillna(0.0) - item("preferred").fillna(0.0)
        gross = item("gross_profit").fillna(item("revenue") - item("cogs"))
        assets = item("assets")

        now = prices.iloc[-1].reindex(tickers)
        cap_now = accounts.market_cap.reindex(tickers)
        me_december = cap_now * prices.loc[december].reindex(tickers) / now
        me_june = cap_now * prices.loc[formation].reindex(tickers) / now
        sic = accounts.industry.reindex(tickers)

        firms = pd.DataFrame(
            {
                "period_end": pd.Series(_pick(accounts.annual("period_end"), row), index=tickers),
                "assets": assets,
                "book": book,
                "gross": gross,
                "sic": sic,
                "bm": book / me_december,
                "gp": gross / assets,
                "me_june": me_june,
            },
            index=tickers,
        )
        keep = (
            pd.Series(found, index=tickers)
            & ~sic.between(FINANCIAL_SIC_MIN, FINANCIAL_SIC_MAX)
            & equity.notna()
            & (book > 0.0)
            & (assets > 0.0)
            & (me_december > 0.0)
            & (me_june > 0.0)
            & np.isfinite(firms["bm"])
            & np.isfinite(firms["gp"])
            & np.isfinite(me_june)
        )
        eligible = firms[keep].sort_index()
        return eligible.drop_duplicates(subset=["period_end", "assets", "book", "gross", "sic"])
