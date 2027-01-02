"""Low-minus-high operating accruals decile spread on S&P 500 stocks.

Paper: Chu, Y., Hirshleifer, D. A. and Ma, L. (2020), "The Causal Effect of
Limits to Arbitrage on Asset Pricing Anomalies", The Journal of Finance.
doi:10.1111/jofi.12947

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members as of that date
   and form a new portfolio from them.
2. Use annual accounts with the Fama-French timing: fiscal years ending in
   calendar year t-1 serve the holding months from July of year t to June of
   year t+1. So at a month-end from June to December of year Y use the fiscal
   year ending in Y-1, and at a month-end from January to May of year Y use the
   fiscal year ending in Y-2. Only filings made before the decision date are
   used.
3. For each stock compute accruals = [(change in current_assets - change in cash
   and short-term investments) - (change in current_liabilities - change in
   debt_current - change in tax_payable) - depreciation] / assets of the prior
   fiscal year. Changes are that fiscal year minus the one before it,
   depreciation is that of the later year, and cash and short-term investments =
   cash + short_investments.
4. A stock is left out if either fiscal year is not available, if
   current_assets, current_liabilities or cash is missing in either year, if
   depreciation is missing, or if prior-year assets are missing or not positive.
   A missing short_investments, debt_current or tax_payable counts as zero. It
   is also left out if it lacks a month-end price for this month or the previous
   one.
5. Rank the eligible stocks by accruals and cut them into deciles. The long leg
   is the decile with the lowest accruals and the short leg is the decile with
   the highest accruals. Each leg holds floor(N/10) stocks, where N is the
   number of eligible stocks.
6. Within each leg, weight each stock in proportion to its gross return over the
   month just ended (this month-end adjusted close divided by the previous
   month-end adjusted close). Scale the long weights to sum to +100% of NAV and
   the short weights to sum to -100%.
7. Hold the portfolio for one month, until the next month-end rebalance. All
   other stocks have zero weight, and if fewer than 20 stocks are eligible the
   portfolio stays in cash. Orders fill at the next session's close.

Implementation notes
* The fiscal year is chosen by the calendar year of its period end. If two annual
  periods end in the target year, the later one is used. The prior fiscal year is
  the annual record ending 300 to 430 days earlier. There is no fallback to an
  older year. Only annual records are used.
* A missing short_investments, debt_current or tax_payable is zero in the year
  where it is missing, as rule 4 says, even if the other year reports it.
* The previous month-end close is the last row of an earlier calendar month. On
  the engine's forced first decision (not a month-end) the latest close stands in
  for this month-end close.
* Ties in accruals are broken by ticker name.
* Each leg is scaled to 1 less a negligible margin, so that rounding cannot push
  gross exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FIRST_MONTH_FOR_LAST_YEAR = 6
MIN_GAP_DAYS = 300
MAX_GAP_DAYS = 430
MIN_ELIGIBLE = 20
DECILES = 10
LEG = 1.0 - 1e-9


def zero_if_missing(values: np.ndarray) -> np.ndarray:
    return np.where(np.isnan(values), 0.0, values)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 45

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        earlier = prices.loc[months < months[-1]]
        if earlier.empty:
            return {}
        gross = prices.iloc[-1] / earlier.iloc[-1]

        accruals = self._accruals(ctx)
        table = pd.DataFrame({"accruals": accruals, "gross": gross.reindex(accruals.index)})
        table = table[np.isfinite(table["gross"]) & (table["gross"] > 0.0)]
        if len(table) < MIN_ELIGIBLE:
            return {}

        ranked = table.sort_index().sort_values("accruals", kind="stable")
        size = len(ranked) // DECILES
        long_leg = ranked["gross"].iloc[:size]
        short_leg = ranked["gross"].iloc[-size:]

        target = {t: float(LEG * g / long_leg.sum()) for t, g in long_leg.items()}
        target.update({t: float(-LEG * g / short_leg.sum()) for t, g in short_leg.items()})
        return target

    def _accruals(self, ctx: Context) -> pd.Series:
        """Accruals of the members with a usable pair of fiscal years."""
        accounts = ctx.accounts
        last_year = ctx.date.month >= FIRST_MONTH_FOR_LAST_YEAR
        target_year = ctx.date.year - (1 if last_year else 2)

        period_end = accounts.annual("period_end")
        ends = period_end.to_numpy(dtype="datetime64[ns]")
        missing = np.isnat(ends)
        years = ends.astype("datetime64[Y]").astype(np.int64) + 1970
        days = np.where(missing, np.nan, ends.astype("datetime64[D]").astype(np.int64))
        columns = np.arange(ends.shape[1])

        # Current year: the latest period ending in the target calendar year.
        in_year = ~missing & (years == target_year)
        current = np.argmax(np.where(in_year, days, -np.inf), axis=0)
        # Prior year: the record ending about one year before the current one.
        gap = days[current, columns] - days
        is_prior = (gap >= MIN_GAP_DAYS) & (gap <= MAX_GAP_DAYS)
        prior = np.argmax(np.where(is_prior, days, -np.inf), axis=0)

        def pick(item: str) -> tuple[np.ndarray, np.ndarray]:
            values = accounts.annual(item).to_numpy(dtype=float)
            return values[current, columns], values[prior, columns]

        ca_now, ca_before = pick("current_assets")
        cash_now, cash_before = pick("cash")
        sti_now, sti_before = (zero_if_missing(v) for v in pick("short_investments"))
        cl_now, cl_before = pick("current_liabilities")
        std_now, std_before = (zero_if_missing(v) for v in pick("debt_current"))
        tax_now, tax_before = (zero_if_missing(v) for v in pick("tax_payable"))
        depreciation, _ = pick("depreciation")
        _, assets_before = pick("assets")

        change_che = (cash_now + sti_now) - (cash_before + sti_before)
        change_assets = (ca_now - ca_before) - change_che
        change_liabilities = (cl_now - cl_before) - (std_now - std_before) - (tax_now - tax_before)
        denominator = np.where(assets_before > 0.0, assets_before, np.nan)
        accruals = (change_assets - change_liabilities - depreciation) / denominator

        valid = in_year.any(axis=0) & is_prior.any(axis=0) & np.isfinite(accruals)
        return pd.Series(accruals[valid], index=period_end.columns[valid])
