"""Accrual factor (CMA): long low-accrual, short high-accrual S&P 500 stocks.

Paper: Hirshleifer, D. A., Hou, K. and Teoh, S. H. (2012), "The Accrual Anomaly:
Risk or Mispricing?", Management Science 58(2), 320-335.
doi:10.1287/mnsc.1100.1289

Rules (meta.json "rules"):
1. Decide at the last session of every month. The formation date F is the most
   recent last session of June on or before the decision date (the decision date
   itself in June). The stocks considered are the S&P 500 members on the decision
   date that have a price at F, a June market value and computable accruals. The
   June market value is the current market value multiplied by the adjusted close
   at F and divided by the adjusted close on the decision date (our choice).
2. Operating accruals = [(change in current assets - change in cash) - (change
   in current liabilities - change in short-term debt - change in taxes payable)
   - depreciation and amortisation] / total assets of the prior fiscal year.
   Changes are from one fiscal year to the next. Cash is cash plus
   short_investments, short-term debt is debt_current, taxes payable is
   tax_payable, and depreciation is the latest year's depreciation. A missing
   short_investments, debt_current or tax_payable counts as zero. A stock is left
   out if current_assets, current_liabilities or cash is missing in either year,
   if depreciation is missing, or if prior-year assets are missing or not
   positive (our choice).
3. For the formation in June of year t, use the fiscal year whose period ends in
   calendar year t-1 and the fiscal year before it, and only filings dated before
   F. A stock without that fiscal year is left out.
4. Size groups: at each formation, a stock is Small if its June market value is
   below the median of the eligible stocks and Big otherwise. The median is taken
   over S&P 500 members, in place of the NYSE median.
5. Accrual groups, sorted independently of size: Low is accruals at or below the
   30th percentile of the eligible stocks, High is accruals above the 70th
   percentile, and the middle 40% is not held. The breakpoints are taken over
   S&P 500 members, in place of NYSE firms. The assignments use only June data
   and stay in force from July of year t to June of year t+1.
6. Within each of the four portfolios Small/Low, Big/Low, Small/High and
   Big/High, weight stocks by market value on the decision date (value
   weighting), refreshed every month-end.
7. Go long Small/Low and Big/Low with 50% of NAV each and short Small/High and
   Big/High with 50% of NAV each (100% long, 100% short), reset to these totals
   every month-end. If any of the four portfolios is empty, hold nothing (our
   choice).

Implementation notes
* Stateless: every month-end rebuilds the June sort from F. The forced first
  decision (late 2017) therefore uses the June 2017 formation.
* F is the last session of the latest June in the price window. In June, the
  decision date counts as F only when it is the month-end.
* "Filings dated before F" is applied to the "filed" date of both fiscal years.
  That is the date the figures were last filed, so a fiscal year re-filed on or
  after F is left out: the version known at F cannot be recovered.
* If two fiscal years end in calendar year t-1, the later one is used. The prior
  year is the annual record immediately before it, and must end 270 to 460 days
  (about 9 to 15 months) earlier.
* A missing close at F or on the decision date is filled with the last earlier
  close; a stock with none is left out. Market values must be positive.
* Each 50% leg is scaled by 0.9999 so that rounding cannot push gross exposure
  above the limit of 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTH = 6
LOW_QUANTILE = 0.30
HIGH_QUANTILE = 0.70
LEG = 0.50 * 0.9999
MIN_GAP_DAYS = 270
MAX_GAP_DAYS = 460


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.accounts is None:
            return {}
        june = prices.index[prices.index.month == FORMATION_MONTH]
        if ctx.date.month == FORMATION_MONTH and not ctx.is_month_end:
            june = june[june.year < ctx.date.year]
        if len(june) == 0:
            return {}
        formation = june[-1]

        members = list(ctx.accounts.tickers)
        closes = prices.ffill().reindex(columns=members)
        market_cap = ctx.accounts.market_cap.reindex(members)
        table = pd.DataFrame(
            {
                "accruals": self._accruals(ctx, formation),
                "june_value": market_cap * closes.loc[formation] / closes.iloc[-1],
                "value": market_cap,
            },
            index=members,
        )
        table = table.replace([np.inf, -np.inf], np.nan).dropna()
        table = table[(table["june_value"] > 0) & (table["value"] > 0)]
        if table.empty:
            return {}

        small = table["june_value"] < table["june_value"].median()
        low = table["accruals"] <= table["accruals"].quantile(LOW_QUANTILE)
        high = table["accruals"] > table["accruals"].quantile(HIGH_QUANTILE)
        portfolios = ((small & low, 1.0), (~small & low, 1.0), (small & high, -1.0), (~small & high, -1.0))

        weights: dict[str, float] = {}
        for selected, side in portfolios:
            values = table.loc[selected, "value"]
            if values.empty:
                return {}
            for ticker, share in (values / values.sum()).items():
                weights[ticker] = float(side * LEG * share)
        return weights

    def _accruals(self, ctx: Context, formation: pd.Timestamp) -> pd.Series:
        """Operating accruals per member for the June formation at ``formation``."""
        accounts = ctx.accounts
        members = list(accounts.tickers)
        ends = accounts.annual("period_end").to_numpy()
        filed = accounts.annual("filed").to_numpy()
        known = filed < formation.to_datetime64()
        end_year = ends.astype("datetime64[Y]").astype(int) + 1970

        # Rows run from the latest fiscal year backwards: the first match is the later one.
        matches = known & (end_year == formation.year - 1)
        columns = np.arange(len(members))
        latest = matches.argmax(axis=0)
        prior = np.minimum(latest + 1, len(ends) - 1)
        gap = (ends[latest, columns] - ends[prior, columns]) / np.timedelta64(1, "D")
        valid = (
            matches.any(axis=0)
            & (prior > latest)
            & known[prior, columns]
            & (gap >= MIN_GAP_DAYS)
            & (gap <= MAX_GAP_DAYS)
        )

        def pair(item: str) -> tuple[pd.Series, pd.Series]:
            values = accounts.annual(item).to_numpy(dtype=float)
            now = pd.Series(np.where(valid, values[latest, columns], np.nan), index=members)
            before = pd.Series(np.where(valid, values[prior, columns], np.nan), index=members)
            return now, before

        def change(item: str, missing_is_zero: bool = False) -> pd.Series:
            now, before = pair(item)
            if missing_is_zero:
                now, before = now.fillna(0.0), before.fillna(0.0)
            return now - before

        d_cash = change("cash") + change("short_investments", missing_is_zero=True)
        d_assets = change("current_assets") - d_cash
        d_liabilities = (
            change("current_liabilities")
            - change("debt_current", missing_is_zero=True)
            - change("tax_payable", missing_is_zero=True)
        )
        depreciation, _ = pair("depreciation")
        _, prior_assets = pair("assets")
        return (d_assets - d_liabilities - depreciation) / prior_assets.where(prior_assets > 0)
