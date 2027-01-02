"""q-factor model ROE factor: high minus low return on equity.

Paper: Hou, K., Xue, C. and Zhang, L. (2015), "Digesting Anomalies: An Investment
Approach", Review of Financial Studies 28(3), 650-705. doi:10.1093/rfs/hhu068

Rules (meta.json "rules"):
1. Universe: on each month-end decision date, take the S&P 500 members on that
   date. Exclude financial firms (SIC codes 6000-6999) and firms with negative or
   zero book equity (the quarterly book equity of rule 2). Names missing any
   input needed below are left out.
2. Quarterly book equity is shareholders' equity plus deferred taxes
   (deferred_tax, zero if missing) minus preferred stock (preferred, zero if
   missing). Shareholders' equity is the reported equity item, or total assets
   minus total liabilities if equity is missing.
3. ROE is the quarter's income before extraordinary items divided by the book
   equity of the fiscal quarter before it. If income_before_extraordinary is
   missing, use net_income (our choice). The lagged book equity must be positive.
4. ROE uses the most recent fiscal quarter filed with the SEC before the decision
   date, and it is updated every month. The quarter's period end must be no more
   than 6 months before the decision date (our choice).
5. Size is fixed once a year. At the end of June of year t, split stocks into
   small and big at the median market value of the eligible members. The June
   market value is the decision date's market value times the ratio of the
   adjusted close on the last session of June to the adjusted close on the
   decision date (our choice of reconstruction). The assignment applies from the
   June month-end decision of year t through the May month-end decision of year
   t+1.
6. Investment-to-assets is total assets of the fiscal year ending in calendar year
   t-1 minus total assets of the fiscal year before, divided by the latter. It is
   sorted in June of year t into low (bottom 30%), middle (40%) and high (top
   30%) groups, with breakpoints from the eligible members. The values stay fixed
   until the next June sort.
7. At every month-end, independently sort the eligible stocks on the latest ROE
   into low (bottom 30%), middle (40%) and high (top 30%) groups, with
   breakpoints from the eligible members.
8. Intersect the 2 size, 3 investment and 3 ROE groups into 18 portfolios. Within
   each, weight stocks by their market value on the decision date. Rebalance
   every month.
9. Long leg: the six portfolios in the high-ROE group, each given 1/6 of +100% of
   NAV. Short leg: the six portfolios in the low-ROE group, each given 1/6 of
   -100% of NAV. The middle-ROE portfolios are not held. If one of the six cells
   on a side is empty, share that side's 100% equally among the non-empty cells
   (our choice). Gross exposure is 200% and net exposure is zero.

Implementation notes
* t is the decision date's year from June on, otherwise the year before.
* All three sorts are independent and use the same eligible set, recomputed at
  each decision. "Small" is at or below the median; "low" is at or below the 30th
  percentile and "high" is above the 70th.
* The fiscal quarter before the latest one must end 60 to 135 days earlier (this
  allows 12- to 17-week quarters). The fiscal year before must end 330 to 400
  days earlier. Otherwise the stock is left out.
* No state is kept between calls, so the June values are recomputed from the
  accounts as known at the decision date. A later restatement can change them.
* The market value is the whole company's for each share class. Classes are
  recognised by identical latest-quarter accounts, and the value is split equally
  between them when weighting, so a company is not counted twice.
* Each leg is a hair under 100% so rounding cannot push gross exposure above 2.
* If a whole side has no stocks, nothing is held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

FORMATION_MONTH = 6
FINANCIAL_SIC = (6000, 6999)
STALE_MONTHS = 6
QUARTER_GAP_DAYS = (60, 135)
YEAR_GAP_DAYS = (330, 400)
LOW_QUANTILE = 0.30
HIGH_QUANTILE = 0.70
LEG = 1.0 - 1e-9


def _investment_to_assets(accounts: Accounts, fiscal_year: int) -> pd.Series:
    """Asset growth of the fiscal year ending in calendar year ``fiscal_year``."""
    assets = accounts.annual("assets")
    ends = accounts.annual("period_end")
    growth = pd.Series(np.nan, index=assets.columns)
    found = pd.Series(False, index=assets.columns)
    for k in range(len(assets) - 1):
        match = (ends.iloc[k].dt.year == fiscal_year) & ~found
        gap = (ends.iloc[k] - ends.iloc[k + 1]).dt.days
        valid = match & gap.between(*YEAR_GAP_DAYS) & (assets.iloc[k + 1] > 0)
        growth = growth.where(~valid, assets.iloc[k] / assets.iloc[k + 1] - 1.0)
        found = found | match
    return growth


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 270

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        tickers = list(accounts.tickers)
        year = ctx.date.year if ctx.date.month >= FORMATION_MONTH else ctx.date.year - 1

        june_days = prices.index[(prices.index.year == year) & (prices.index.month == FORMATION_MONTH)]
        if len(june_days) == 0:
            return {}
        closes = prices.reindex(columns=tickers)
        june_ratio = closes.loc[june_days[-1]] / closes.iloc[-1]

        # Quarterly book equity and ROE.
        assets = accounts.quarterly("assets")
        equity = accounts.quarterly("equity").fillna(assets - accounts.quarterly("liabilities"))
        book = (equity + accounts.quarterly("deferred_tax").fillna(0.0)
                - accounts.quarterly("preferred").fillna(0.0))
        income = accounts.quarterly("income_before_extraordinary").iloc[0].fillna(
            accounts.quarterly("net_income").iloc[0])
        lagged_book = book.iloc[1]
        roe = income / lagged_book.where(lagged_book > 0)

        ends = accounts.quarterly("period_end")
        fresh = ends.iloc[0] >= ctx.date - pd.DateOffset(months=STALE_MONTHS)
        consecutive = (ends.iloc[0] - ends.iloc[1]).dt.days.between(*QUARTER_GAP_DAYS)

        sic = pd.to_numeric(accounts.industry.reindex(tickers), errors="coerce")
        non_financial = sic.notna() & ~sic.between(*FINANCIAL_SIC)

        value = accounts.market_cap.reindex(tickers)
        data = pd.DataFrame(
            {"roe": roe, "ia": _investment_to_assets(accounts, year - 1),
             "june_value": value * june_ratio, "value": value},
            index=tickers)
        eligible = non_financial & (book.iloc[0] > 0) & fresh & consecutive & (value > 0)
        data = data[eligible].replace([np.inf, -np.inf], np.nan).dropna()
        if data.empty:
            return {}

        # Split the company value between share classes of the same company.
        identity = pd.DataFrame(
            {"assets": assets.iloc[0], "equity": equity.iloc[0], "income": income,
             "end": ends.iloc[0], "filed": accounts.quarterly("filed").iloc[0]},
            index=tickers).loc[data.index]
        classes = identity.groupby(list(identity.columns), dropna=False)["assets"].transform("size")
        stock_value = data["value"] / classes

        small = data["june_value"] <= data["june_value"].median()
        ia_low = data["ia"] <= data["ia"].quantile(LOW_QUANTILE)
        ia_high = data["ia"] > data["ia"].quantile(HIGH_QUANTILE)
        ia_mid = ~ia_low & ~ia_high
        roe_low = data["roe"] <= data["roe"].quantile(LOW_QUANTILE)
        roe_high = data["roe"] > data["roe"].quantile(HIGH_QUANTILE)

        target: dict[str, float] = {}
        for leg, roe_group in ((LEG, roe_high), (-LEG, roe_low)):
            cells = []
            for size_group in (small, ~small):
                for ia_group in (ia_low, ia_mid, ia_high):
                    members = stock_value[roe_group & size_group & ia_group]
                    if len(members) > 0:
                        cells.append(members)
            if not cells:
                return {}
            for members in cells:
                cell_weights = members / members.sum() * (leg / len(cells))
                for ticker, weight in cell_weights.items():
                    target[ticker] = float(weight)
        return target
