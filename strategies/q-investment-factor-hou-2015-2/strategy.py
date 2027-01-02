"""q-factor model investment factor: low minus high asset growth.

Paper: Hou, K., Xue, C. and Zhang, L. (2015), "Digesting Anomalies: An
Investment Approach", Review of Financial Studies 28(3), 650-705.
doi:10.1093/rfs/hhu068

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members of that date.
   Leave out financial firms (SIC 6000-6999, our choice of codes) and firms whose
   book equity is zero or negative. Trades execute at the next session's close
   (our choice).
2. Book equity of a fiscal quarter is shareholders' equity (equity; if missing,
   assets minus liabilities), plus deferred_tax (0 if missing), minus preferred
   (0 if missing).
3. ROE is income_before_extraordinary of the most recent fiscal quarter filed
   before the decision date, divided by book equity of the fiscal quarter before
   it (if income_before_extraordinary is missing, net_income is used, our
   choice). A firm without these figures is left out.
4. Investment-to-assets for the sort of June of year t is total assets of the
   fiscal year ending in calendar year t-1, minus total assets of the fiscal year
   before, divided by the latter. A firm without both figures is left out.
5. Size and investment-to-assets are sorted once a year at the end of June and
   kept until the next June. Size splits at the median June-end market value into
   small and big. Investment-to-assets splits at the 30th and 70th percentiles
   into low, middle and high. Breakpoints are taken over the eligible S&P 500
   members (our choice, in place of NYSE breakpoints). June market value is
   today's market value times the ratio of the June-end to today's adjusted close
   (our choice).
6. At every month-end, independently of the other two sorts, split the eligible
   stocks by ROE at the 30th and 70th percentiles (over eligible S&P 500
   members, our choice) into low, medium and high.
7. Intersect the two size, three investment and three ROE groups into 18
   portfolios. Within each, weight stocks by their market value on the decision
   date (our choice of weighting date). Rebalance all of them monthly.
8. Go long the six low investment-to-assets portfolios with one sixth of 100% of
   NAV each, and short the six high investment-to-assets portfolios with one
   sixth of 100% of NAV each. Middle-investment stocks get zero weight, so the
   book is 100% long and 100% short. If one of the six portfolios on a side is
   empty, that side is split equally over its non-empty ones (our choice).

Implementation notes
* t is the year of the latest June month-end at or before the decision date (the
  end-of-June decision already uses the new sort). No state is kept, so the June
  sort is rebuilt at every decision from the members on that date and the
  figures known then (including any later restatements).
* The annual figure is the latest fiscal year whose period ends in calendar year
  t-1, and the one before it; the earlier assets must be positive.
* The June-end close is the close of the last session on or before June 30 of
  year t. A stock without it is left out until the next June.
* The quarter before the latest one counts only if its period ended 60 to 135
  days earlier (consecutive fiscal quarters, allowing 12- to 17-week quarters).
  The non-positive book equity exclusion applies to this lagged book equity.
* Size and investment breakpoints use eligible stocks with both figures; ROE
  breakpoints use eligible stocks with a valid ROE. A value on a breakpoint goes
  to the lower group. A stock is held only if it has all three assignments.
* If either side has no stock at all, nothing is held.
* Each side is a hair under 100% so that rounding cannot push gross exposure
  above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

FIN_SIC_LOW = 6000
FIN_SIC_HIGH = 6999
SORT_MONTH = 6
LOW_PCT = 0.30
HIGH_PCT = 0.70
MIN_QUARTER_GAP_DAYS = 60
MAX_QUARTER_GAP_DAYS = 135
SIDE_WEIGHT = 1.0 - 1e-9


def lagged_book_equity(a: Accounts) -> pd.Series:
    """Book equity of the fiscal quarter before the latest reported one."""
    equity = a.quarterly("equity").loc[1]
    equity = equity.fillna(a.quarterly("assets").loc[1] - a.quarterly("liabilities").loc[1])
    book = (equity
            + a.quarterly("deferred_tax").loc[1].fillna(0.0)
            - a.quarterly("preferred").loc[1].fillna(0.0))
    ends = a.quarterly("period_end")
    gap = (ends.loc[0] - ends.loc[1]).dt.days
    return book.where(gap.between(MIN_QUARTER_GAP_DAYS, MAX_QUARTER_GAP_DAYS))


def asset_growth(a: Accounts, fiscal_year: int) -> pd.Series:
    """Asset growth of the latest fiscal year ending in calendar year ``fiscal_year``."""
    table = a.annual("assets")
    assets = table.to_numpy(dtype=float)
    ends = a.annual("period_end").to_numpy()
    years = ends.astype("datetime64[Y]").astype(np.int64) + 1970
    match = years[:-1] == fiscal_year
    found = match.any(axis=0)
    row = match.argmax(axis=0)  # the first match is the latest
    cols = np.arange(assets.shape[1])
    current = assets[row, cols]
    previous = assets[row + 1, cols]
    previous = np.where(previous > 0.0, previous, np.nan)
    growth = np.where(found, current / previous - 1.0, np.nan)
    return pd.Series(growth, index=table.columns)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        a = ctx.accounts
        if a is None:
            return {}
        members = pd.Index(a.tickers)

        # Year t of the latest June sort and the close on that June's last session.
        date = ctx.date
        sorted_this_year = date.month > SORT_MONTH or (date.month == SORT_MONTH and ctx.is_month_end)
        year = date.year if sorted_this_year else date.year - 1
        june = prices.loc[prices.index <= pd.Timestamp(year=year, month=SORT_MONTH, day=30)]
        if june.empty:
            return {}

        cap = a.market_cap.reindex(members).astype(float)
        cap = cap.where(cap > 0.0)
        june_cap = cap * june.iloc[-1].reindex(members) / prices.iloc[-1].reindex(members)
        june_cap = june_cap.where(june_cap > 0.0)

        # ROE and eligibility.
        book = lagged_book_equity(a).reindex(members)
        income = a.quarterly("income_before_extraordinary").loc[0]
        income = income.fillna(a.quarterly("net_income").loc[0]).reindex(members)
        roe = (income / book.where(book > 0.0)).replace([np.inf, -np.inf], np.nan)
        sic = pd.to_numeric(a.industry.reindex(members), errors="coerce")
        eligible = ~sic.between(FIN_SIC_LOW, FIN_SIC_HIGH) & ~(book <= 0.0)

        growth = asset_growth(a, year - 1).reindex(members).replace([np.inf, -np.inf], np.nan)

        # Breakpoints.
        annual_ok = eligible & june_cap.notna() & growth.notna()
        roe_ok = eligible & roe.notna()
        if not annual_ok.any() or not roe_ok.any():
            return {}
        size_break = june_cap[annual_ok].median()
        growth_low, growth_high = growth[annual_ok].quantile([LOW_PCT, HIGH_PCT]).to_numpy()
        roe_low, roe_high = roe[roe_ok].quantile([LOW_PCT, HIGH_PCT]).to_numpy()

        # Group assignments of the stocks that have all three.
        held = members[(annual_ok & roe_ok & cap.notna()).to_numpy()]
        cap = cap[held]
        size_group = (june_cap[held] > size_break).astype(int)
        growth_group = (growth[held] > growth_low).astype(int) + (growth[held] > growth_high).astype(int)
        roe_group = (roe[held] > roe_low).astype(int) + (roe[held] > roe_high).astype(int)

        target: dict[str, float] = {}
        for group, sign in ((0, 1.0), (2, -1.0)):  # long low growth, short high growth
            cells: list[pd.Series] = []
            for size in (0, 1):
                for profit in (0, 1, 2):
                    mask = (growth_group == group) & (size_group == size) & (roe_group == profit)
                    if mask.any():
                        cells.append(cap[mask] / cap[mask].sum())
            if not cells:
                return {}
            for cell in cells:
                for ticker, share in cell.items():
                    target[ticker] = float(sign * SIDE_WEIGHT * share / len(cells))
        return target
