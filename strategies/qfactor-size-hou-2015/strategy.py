"""q-factor size factor: small minus big, balanced on asset growth and ROE.

Paper: Hou, K., Xue, C. and Zhang, L. (2015), "Digesting Anomalies: An Investment
Approach", Review of Financial Studies 28(3), 650-705. doi:10.1093/rfs/hhu068

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date. Leave
   out financial companies (SIC 6000-6999, our choice of codes) and companies whose
   book equity is zero or negative (tested on the one-quarter-lagged book equity
   used for ROE, our choice). A company also needs every input below; if one is
   missing it is left out (our choice).
2. Quarterly book equity is equity (if missing, assets minus liabilities), plus
   deferred_tax (0 if missing), minus preferred (0 if missing).
3. Size: take each company's market value on the last session of the most recent
   June (June of year t). Split at the median of the eligible members (our choice
   of universe for the median): at or below it is small, above it is big. The group
   holds from the June month-end through the May month-end of year t+1.
4. Asset growth: total assets of the fiscal year ending in calendar year t-1,
   divided by total assets of the fiscal year before, minus 1, where t is the year
   of that most recent June. Split into three groups at the 30th and 70th
   percentiles of the eligible members (low 30%, middle 40%, high 30%). The group
   holds for the same July-to-June period.
5. ROE, re-sorted every month: income_before_extraordinary (net_income if missing,
   our choice) of the latest fiscal quarter filed before the decision date, divided
   by the book equity of the quarter before it. Split into three groups at the 30th
   and 70th percentiles of the eligible members.
6. The three sorts are independent. Their intersections give 2 x 3 x 3 = 18
   portfolios. Within each portfolio, weight the stocks by their market value on
   the decision date.
7. Hold each of the nine small portfolios at +1/9 of NAV and each of the nine big
   portfolios at -1/9 of NAV, so the long side is 100% and the short side 100%. If
   a portfolio is empty, share its side's 100% equally among that side's non-empty
   portfolios (our choice).
8. Rebalance monthly: ROE groups and value weights are rebuilt every month-end,
   while the size and asset-growth groups are renewed only at the June month-end.
   Trades execute at the next session's close.

Implementation notes
* The most recent June is the last June session on or before the decision date
  (on the June month-end itself, the new one).
* The strategy keeps no state, so the June groups are recomputed each month over
  that date's eligible members, from the same June date and fiscal year, in the
  version of the accounts known on the decision date.
* June market value = market value on the decision date x (adjusted close at the
  June month-end / adjusted close on the decision date). A member with no close on
  that June date is left out.
* The fiscal year "ending in t-1" is the latest annual period ending in that
  calendar year; the year before is the one ending 9 to 15 months earlier.
* The lagged quarter is the one ending 2 to 4 months (60 to 125 days) before the
  latest reported quarter.
* A company with no SIC code is left out.
* Share classes of one company (identical accounting inputs) split the company's
  market value equally in the value weights. Size uses the whole company.
* If either size side is empty, hold nothing. Weights are scaled by 0.99999 so
  that rounding cannot take gross exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FIN_SIC_FIRST = 6000
FIN_SIC_LAST = 6999
LOW_PCT = 0.30
HIGH_PCT = 0.70
YEAR_GAP_DAYS = (274, 456)      # 9 to 15 months
QUARTER_GAP_DAYS = (60, 125)    # 2 to 4 months
GROSS_SCALE = 0.99999
DAY = np.timedelta64(1, "D")


def _pick(table: np.ndarray, score: np.ndarray) -> np.ndarray:
    """Per column, the value in the row with the lowest finite score (else NaN)."""
    row = np.argmin(score, axis=0)
    col = np.arange(score.shape[1])
    return np.where(np.isfinite(score[row, col]), table[row, col], np.nan)


def _terciles(values: pd.Series) -> np.ndarray:
    """0 = at or below the 30th percentile, 2 = above the 70th, 1 = the rest."""
    low, high = values.quantile(LOW_PCT), values.quantile(HIGH_PCT)
    return np.where(values <= low, 0, np.where(values > high, 2, 1))


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        a = ctx.accounts
        date = ctx.date
        new_june = date.month == 6 and ctx.is_month_end
        june_year = date.year if date.month > 6 or new_june else date.year - 1
        june_rows = prices.index[(prices.index.year == june_year) & (prices.index.month == 6)]
        if a is None or len(june_rows) == 0:
            return {}
        tickers = list(a.tickers)

        # Asset growth: fiscal year ending in calendar year t-1 against the one before.
        year_end = a.annual("period_end").to_numpy(dtype="datetime64[ns]")
        assets = a.annual("assets").to_numpy(dtype=float)
        start = np.datetime64(f"{june_year - 1}-01-01", "ns")
        stop = np.datetime64(f"{june_year}-01-01", "ns")
        in_year = (year_end >= start) & (year_end < stop)
        score = np.where(in_year, -((year_end - start) / DAY), np.inf)
        assets_end = _pick(assets, score)
        chosen_end = _pick(((year_end - start) / DAY), score)
        gap = chosen_end - (year_end - start) / DAY
        is_before = (gap >= YEAR_GAP_DAYS[0]) & (gap <= YEAR_GAP_DAYS[1])
        assets_before = _pick(assets, np.where(is_before, np.abs(gap - 365.0), np.inf))

        # ROE: latest quarter's income over the previous quarter's book equity.
        equity = a.quarterly("equity").fillna(a.quarterly("assets") - a.quarterly("liabilities"))
        book = equity + a.quarterly("deferred_tax").fillna(0.0) - a.quarterly("preferred").fillna(0.0)
        quarter_end = a.quarterly("period_end").to_numpy(dtype="datetime64[ns]")
        quarter_gap = (quarter_end[0] - quarter_end) / DAY
        is_lag = (quarter_gap >= QUARTER_GAP_DAYS[0]) & (quarter_gap <= QUARTER_GAP_DAYS[1])
        lag_score = np.where(is_lag, np.abs(quarter_gap - 91.0), np.inf)
        book_lag = _pick(book.to_numpy(dtype=float), lag_score)
        income = a.quarterly("income_before_extraordinary").iloc[0].fillna(a.quarterly("net_income").iloc[0])

        cap = a.market_cap.reindex(tickers).astype(float)
        june_price = prices.loc[june_rows[-1]].reindex(tickers)
        last_price = prices.iloc[-1].reindex(tickers)

        data = pd.DataFrame(
            {
                "sic": pd.to_numeric(a.industry.reindex(tickers), errors="coerce"),
                "cap": cap,
                "june_cap": cap * june_price / last_price,
                "assets_end": assets_end,
                "assets_before": assets_before,
                "book": book_lag,
                "income": income.reindex(tickers).astype(float),
            },
            index=tickers,
        )
        data = data.replace([np.inf, -np.inf], np.nan).dropna()
        data = data[
            ~data["sic"].between(FIN_SIC_FIRST, FIN_SIC_LAST)
            & (data["book"] > 0.0)
            & (data["assets_before"] > 0.0)
            & (data["cap"] > 0.0)
            & (data["june_cap"] > 0.0)
        ]
        if data.empty:
            return {}

        # Share classes report the whole company each: split it between them.
        company = ["assets_end", "assets_before", "book", "income"]
        classes = data.groupby(company)["cap"].transform("size")

        small = data["june_cap"] <= data["june_cap"].median()
        if small.all() or not small.any():
            return {}
        sorts = pd.DataFrame(
            {
                "value": data["cap"] / classes,
                "growth": _terciles(data["assets_end"] / data["assets_before"] - 1.0),
                "roe": _terciles(data["income"] / data["book"]),
            },
            index=data.index,
        )

        result: dict[str, float] = {}
        for members, sign in ((small, 1.0), (~small, -1.0)):
            side = sorts[members]
            cells = side.groupby(["growth", "roe"])["value"]
            share = side["value"] / cells.transform("sum")
            weight = sign * GROSS_SCALE / cells.ngroups * share
            result.update({ticker: float(w) for ticker, w in weight.items()})
        return result
