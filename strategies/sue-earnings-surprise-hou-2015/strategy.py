"""Earnings surprise (SUE) decile long-short.

Paper: Hou, K., Xue, C. and Zhang, L. (2015), "Digesting Anomalies: An Investment
Approach", Review of Financial Studies 28(3), 650-705. doi:10.1093/rfs/hhu068

Rules (meta.json "rules"):
1. On the last session of each month, start from the S&P 500 members of that
   date. Drop financial firms (SIC 6000-6999) and firms with negative book
   equity in the latest filed quarter. Book equity is equity (if missing, assets
   minus liabilities) plus deferred_tax minus preferred, with missing
   deferred_tax or preferred taken as zero. A firm with a missing SIC code, or
   whose book equity cannot be computed, is kept.
2. For each firm, using only filings made before the decision date, compute
   quarterly earnings per share as income_before_extraordinary (net_income if
   missing) divided by shares_basic (then shares_diluted, then shares). Put all
   quarters on the latest quarter's split basis: walking from newest to oldest,
   if the share count of a quarter divided by that of the quarter before it is
   within 3% of 1.5, 2, 3, 4, 5, 7, 8, 10, 15, 20, 1/2, 1/3, 1/4, 1/5, 1/8 or
   1/10, treat it as a split and multiply the share counts of all older quarters
   by that ratio.
3. SUE is the latest quarter's earnings per share minus that of the same fiscal
   quarter four quarters earlier, divided by the sample standard deviation of
   this four-quarter change over the eight quarters before the latest one. At
   least six of those eight changes are required. A firm has no signal if the
   latest change is unavailable, the standard deviation is zero, or the latest
   quarter ended more than six months before the decision date.
4. Sort the firms with a signal by SUE into ten equal-count deciles, with
   breakpoints taken from these firms.
5. Weight the stocks inside the top decile and inside the bottom decile by market
   value on the decision date. Hold them for one month and form both portfolios
   again at the next month-end.
6. Go long the top SUE decile with weights summing to +100% of NAV and short the
   bottom decile with weights summing to -100% of NAV (gross 200%). All other
   stocks get zero weight.

Implementation notes
* Quarters are ordered by period end. "Four quarters earlier" is the quarter
  whose period ended closest to 365 days before (within 45 days). The eight
  prior quarters are identified by their distance in period end from the latest
  one, so a missing quarter only removes the changes that depend on it.
* A non-positive share count is treated as missing. Splits are detected between
  consecutive available share counts, and the listed split ratio (not the
  observed quotient) is applied to older counts. A quarter with earnings but no
  share count then takes the split-adjusted count of the nearest older quarter
  that has one, else of the nearest newer one.
* A standard deviation below 1e-12 counts as zero.
* Decile = floor(rank * 10 / N), ranking SUE ascending with ties broken by
  ticker. Nothing is held if fewer than 50 firms have a signal.
* Members without a price or a positive market value are skipped before ranking.
* Market value is the whole company's for each share class. Classes are
  recognised by identical latest-quarter figures, and those in the same decile
  share the company's value equally, so it is counted once.
* The engine's forced first decision (not a month-end) forms the portfolios from
  what was known on that date. Weights are scaled by 1 - 1e-9 so that rounding
  cannot push gross exposure above 200%.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SPLIT_RATIOS = (1.5, 2.0, 3.0, 4.0, 5.0, 7.0, 8.0, 10.0, 15.0, 20.0,
                1 / 2, 1 / 3, 1 / 4, 1 / 5, 1 / 8, 1 / 10)
SPLIT_TOLERANCE = 0.03
YEAR_DAYS = 365.0
YEAR_TOLERANCE_DAYS = 45.0
QUARTER_DAYS = 91.3125
PRIOR_QUARTERS = 8
MIN_CHANGES = 6
STALE_MONTHS = 6
MIN_STD = 1e-12
MIN_FIRMS = 50
DECILES = 10
FINANCIAL_SIC = (6000, 6999)
LEG = 1.0 - 1e-9


def split_adjusted_shares(shares: np.ndarray, earnings: np.ndarray) -> np.ndarray:
    """Share counts (newest first) on the latest split basis, gaps filled where there are earnings."""
    adjusted = np.full(len(shares), np.nan)
    factor = 1.0
    newer = None
    for i, count in enumerate(shares):
        if math.isnan(count):
            continue
        if newer is not None:
            ratio = newer / count
            for split in SPLIT_RATIOS:
                if abs(ratio / split - 1.0) <= SPLIT_TOLERANCE:
                    factor *= split
                    break
        adjusted[i] = count * factor
        newer = count

    filled = adjusted.copy()
    for i in range(len(shares)):
        if math.isnan(adjusted[i]) and not math.isnan(earnings[i]):
            older = adjusted[i + 1:][~np.isnan(adjusted[i + 1:])]
            later = adjusted[:i][~np.isnan(adjusted[:i])]
            if len(older):
                filled[i] = older[0]
            elif len(later):
                filled[i] = later[-1]
    return filled


def earnings_surprise(ends: np.ndarray, earnings: np.ndarray, shares: np.ndarray) -> float:
    """SUE from quarters ordered newest first (``ends`` in days); NaN if there is no signal."""
    eps = earnings / split_adjusted_shares(shares, earnings)

    change = np.full(len(ends), np.nan)
    for i in range(len(ends)):
        gap = np.abs(ends - (ends[i] - YEAR_DAYS))
        j = int(np.argmin(gap))
        if gap[j] <= YEAR_TOLERANCE_DAYS:
            change[i] = eps[i] - eps[j]
    if math.isnan(change[0]):
        return math.nan

    prior: dict[int, float] = {}
    for i in range(1, len(ends)):
        back = int(round(float(ends[0] - ends[i]) / QUARTER_DAYS))
        if 1 <= back <= PRIOR_QUARTERS and back not in prior and not math.isnan(change[i]):
            prior[back] = float(change[i])
    if len(prior) < MIN_CHANGES:
        return math.nan

    sigma = float(np.std(list(prior.values()), ddof=1))
    if not sigma > MIN_STD:
        return math.nan
    return float(change[0]) / sigma


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        if accounts is None:
            return {}
        tickers = list(accounts.tickers)

        def table(item: str) -> np.ndarray:
            return accounts.quarterly(item).to_numpy(dtype=float)

        def positive(item: str) -> np.ndarray:
            values = table(item)
            return np.where(values > 0.0, values, np.nan)

        period_end = accounts.quarterly("period_end").to_numpy()
        age = (period_end - ctx.date.to_datetime64()) / np.timedelta64(1, "D")
        stale_limit = (ctx.date - pd.DateOffset(months=STALE_MONTHS) - ctx.date).days

        income = table("income_before_extraordinary")
        earnings = np.where(np.isnan(income), table("net_income"), income)
        shares = positive("shares_basic")
        for item in ("shares_diluted", "shares"):
            shares = np.where(np.isnan(shares), positive(item), shares)

        equity = table("equity")
        assets = table("assets")
        liabilities = table("liabilities")
        deferred = table("deferred_tax")
        preferred = table("preferred")

        last_price = prices.iloc[-1].reindex(tickers).to_numpy(dtype=float)
        market_cap = accounts.market_cap.reindex(tickers).to_numpy(dtype=float)
        industry = accounts.industry.reindex(tickers).to_numpy(dtype=float)

        # (SUE, ticker, market value, company key) of every firm with a signal
        firms: list[tuple[float, str, float, tuple[float, float, float]]] = []
        for col, ticker in enumerate(tickers):
            if not (math.isfinite(last_price[col]) and math.isfinite(market_cap[col]) and market_cap[col] > 0.0):
                continue
            if FINANCIAL_SIC[0] <= industry[col] <= FINANCIAL_SIC[1]:
                continue

            rows = np.flatnonzero(~np.isnan(age[:, col]))
            if len(rows) == 0:
                continue
            rows = rows[np.argsort(-age[rows, col], kind="stable")]
            latest = rows[0]

            book = equity[latest, col]
            if math.isnan(book):
                book = assets[latest, col] - liabilities[latest, col]
            book += np.nan_to_num(deferred[latest, col]) - np.nan_to_num(preferred[latest, col])
            if book < 0.0:
                continue

            if age[latest, col] < stale_limit:
                continue

            sue = earnings_surprise(age[rows, col], earnings[rows, col], shares[rows, col])
            if not math.isfinite(sue):
                continue
            company = (float(age[latest, col]),
                       float(np.nan_to_num(assets[latest, col])),
                       float(np.nan_to_num(earnings[latest, col])))
            firms.append((sue, ticker, float(market_cap[col]), company))

        count = len(firms)
        if count < MIN_FIRMS:
            return {}
        firms.sort(key=lambda firm: (firm[0], firm[1]))

        target: dict[str, float] = {}
        for decile, side in ((DECILES - 1, LEG), (0, -LEG)):
            members = [firm for rank, firm in enumerate(firms) if rank * DECILES // count == decile]
            classes: dict[tuple[float, float, float], int] = {}
            for firm in members:
                classes[firm[3]] = classes.get(firm[3], 0) + 1
            values = {firm[1]: firm[2] / classes[firm[3]] for firm in members}
            total = sum(values.values())
            for ticker, value in values.items():
                target[ticker] = float(side * value / total)
        return target
