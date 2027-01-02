"""Total accruals decile spread: long low accruals, short high accruals.

Paper: Hou, K., Xue, C. and Zhang, L. (2015), "Digesting Anomalies: An Investment
Approach", Review of Financial Studies. doi:10.1093/rfs/hhu068

Rules (meta.json "rules"):
1. Universe: at each annual formation, take the S&P 500 members on that date.
   Exclude financial companies (SIC 6000-6999) and companies with negative book
   equity, where book equity is equity plus deferred_tax minus preferred for the
   fiscal year used in the signal (a missing deferred_tax or preferred counts as
   0; a company with no equity figure or zero book equity is also left out, our
   choice).
2. Total accruals use the fiscal year ending in calendar year t-1 and the fiscal
   year before it (changes are the later minus the earlier). They equal (change in
   current_assets minus change in cash plus short_investments) minus (change in
   current_liabilities minus change in debt_current minus change in tax_payable)
   minus depreciation of the later year. A missing short_investments counts as 0;
   if debt_current or tax_payable is missing in either year, its change counts as
   0 (our choice). A company missing current_assets, cash, current_liabilities or
   assets in either year, or depreciation in the later year, is left out.
3. Scale total accruals by the average of total assets at the ends of those two
   fiscal years. This ratio is the signal.
4. Formation is on the last session of June of each year t, using only filings
   made before that date. Rank the eligible companies on the signal and split them
   into ten deciles, with breakpoints taken from all eligible S&P 500 members (our
   choice, in place of NYSE breakpoints).
5. Buy the lowest-accrual decile and short the highest-accrual decile. This is the
   paper's high-minus-low spread with the sign reversed, which is the direction in
   which it measured a positive average return.
6. Within each decile, weight companies by market value. The long leg is 100% of
   NAV and the short leg 100% of NAV (gross exposure 200%, net zero).
7. Keep the same companies from July of year t to June of year t+1. At each
   month-end, reset the weights within each leg in proportion to current market
   value; a company that is no longer in the index or has no price is dropped and
   its leg is re-weighted to 100% (our choice). Trades execute at the next
   session's close.

Implementation notes
* The selection is carried in ctx.holdings: positive weights are the long leg,
  negative weights the short leg. It is formed anew at every June month-end.
* With no holdings (the first decision of a run), the selection is rebuilt for the
  current formation year from the members on the decision date, using only fiscal
  years whose filing date is before the last session of June t. The filing date is
  the latest one the engine reports, so a year re-filed after that June is left
  out in such a rebuild. Market values are those of the decision date.
* The fiscal year before must end 300 to 430 days before the later one, otherwise
  the company is left out. If two fiscal years end in calendar year t-1, the later
  one is used.
* Deciles are equal-count groups of the ascending ranking, ties broken by ticker.
* A company with an unknown SIC code is not treated as financial. A company
  without a positive market value cannot be weighted and is left out.
* Each member column counts as one company (share classes are not merged).
* With fewer than 50 eligible companies the portfolio is in cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

FORMATION_MONTH = 6
DECILES = 10
MIN_ELIGIBLE = 50
MIN_YEAR_GAP = np.timedelta64(300, "D")
MAX_YEAR_GAP = np.timedelta64(430, "D")
FINANCIAL_SIC = (6000, 6999)
LEG = 1.0 - 1e-9  # 100% per leg, less a rounding margin so gross never exceeds 2


def accrual_signal(a: Accounts, year: int, formation: pd.Timestamp) -> pd.Series:
    """Total accruals / average assets for formation year ``year`` (eligible companies only)."""
    ends_table = a.annual("period_end")
    tickers = ends_table.columns
    ends = ends_table.to_numpy()
    filed = a.annual("filed").to_numpy()
    n_years = ends.shape[0]
    cols = np.arange(len(tickers))

    start = pd.Timestamp(year=year - 1, month=1, day=1).to_datetime64()
    stop = pd.Timestamp(year=year, month=1, day=1).to_datetime64()
    in_year = (ends >= start) & (ends < stop)
    now = in_year.argmax(axis=0)  # row 0 is the latest, so this is the latest match
    before = np.minimum(now + 1, n_years - 1)
    gap = ends[now, cols] - ends[before, cols]
    cutoff = formation.to_datetime64()
    valid = (
        in_year.any(axis=0)
        & (now + 1 < n_years)
        & (gap >= MIN_YEAR_GAP)
        & (gap <= MAX_YEAR_GAP)
        & (filed[now, cols] < cutoff)
        & (filed[before, cols] < cutoff)
    )

    def pair(item: str) -> tuple[pd.Series, pd.Series]:
        values = a.annual(item).to_numpy(dtype=float)
        return (pd.Series(values[now, cols], index=tickers),
                pd.Series(values[before, cols], index=tickers))

    ca, ca_prev = pair("current_assets")
    cash, cash_prev = pair("cash")
    sti, sti_prev = pair("short_investments")
    cl, cl_prev = pair("current_liabilities")
    debt, debt_prev = pair("debt_current")
    tax, tax_prev = pair("tax_payable")
    assets, assets_prev = pair("assets")
    depreciation, _ = pair("depreciation")
    equity, _ = pair("equity")
    deferred, _ = pair("deferred_tax")
    preferred, _ = pair("preferred")

    change_cash = (cash + sti.fillna(0.0)) - (cash_prev + sti_prev.fillna(0.0))
    change_debt = (debt - debt_prev).fillna(0.0)
    change_tax = (tax - tax_prev).fillna(0.0)
    accruals = (
        ((ca - ca_prev) - change_cash)
        - ((cl - cl_prev) - change_debt - change_tax)
        - depreciation
    )
    average_assets = (assets + assets_prev) / 2.0
    signal = accruals / average_assets.where(average_assets > 0.0)

    book = equity + deferred.fillna(0.0) - preferred.fillna(0.0)
    sic = pd.to_numeric(a.industry.reindex(tickers), errors="coerce")
    financial = sic.between(FINANCIAL_SIC[0], FINANCIAL_SIC[1])

    eligible = pd.Series(valid, index=tickers) & (book > 0.0) & ~financial & np.isfinite(signal)
    return signal[eligible]


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cap = ctx.accounts.market_cap.reindex(prices.columns)
        cap = cap[(cap > 0.0) & np.isfinite(cap) & prices.iloc[-1].notna()]

        june_formation = ctx.date.month == FORMATION_MONTH and ctx.is_month_end
        if ctx.holdings and not june_formation:
            held = sorted(ctx.holdings.items())
            long = [name for name, w in held if w > 0.0 and name in cap.index]
            short = [name for name, w in held if w < 0.0 and name in cap.index]
        else:
            long, short = self._form(cap.index, ctx)

        target: dict[str, float] = {}
        for names, sign in ((long, 1.0), (short, -1.0)):
            if not names:
                continue
            values = cap.loc[names]
            for name, share in (values / values.sum()).items():
                target[name] = sign * LEG * float(share)
        return target

    def _form(self, priced: pd.Index, ctx: Context) -> tuple[list[str], list[str]]:
        """Lowest and highest accrual deciles for the current formation year."""
        date = ctx.date
        formed_this_year = date.month > FORMATION_MONTH or (
            date.month == FORMATION_MONTH and ctx.is_month_end)
        year = date.year if formed_this_year else date.year - 1
        # the last weekday of June is its last NYSE session
        formation = pd.offsets.BMonthEnd().rollback(
            pd.Timestamp(year=year, month=FORMATION_MONTH, day=30))

        signal = accrual_signal(ctx.accounts, year, formation)
        signal = signal[signal.index.isin(priced)]
        count = len(signal)
        if count < MIN_ELIGIBLE:
            return [], []

        ranked = signal.sort_index().sort_values(kind="stable").index
        decile = np.arange(count) * DECILES // count
        return list(ranked[decile == 0]), list(ranked[decile == DECILES - 1])
