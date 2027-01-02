"""Earnings momentum on seasonal book income surprise deciles.

Paper: Thomas, J. K. and Zhang, F. (2011), "Tax Expense Momentum", Journal of
Accounting Research. doi:10.1111/j.1475-679x.2011.00409.x

Rules (meta.json "rules"):
1. Universe: on each decision date, the S&P 500 members of that date, all
   sectors, using only accounts filed before that date.
2. Signal for fiscal quarter q: (income before extraordinary items per share in
   q minus the same in q-4) divided by (total assets per share in q-4). q-4 is
   the same fiscal quarter one year earlier. Per-share figures use basic shares
   (diluted, then shares outstanding, if basic is missing; the same item in both
   quarters). Net income replaces income before extraordinary items only if the
   latter is missing in either quarter, and then in both. A stock with a missing
   input or non-positive assets or shares is left out.
3. Per-share figures of q-4 are put on the split basis of q. Let r = shares in q
   / shares in q-4. If r is within 5% of a common split ratio k (1.5, 2, 3, 4,
   5, 6, 7, 8, 10, 15, 20, 50, or the reciprocal of one of these), multiply the
   q-4 shares by k before computing both q-4 per-share figures; otherwise use
   the reported counts. Stocks with r above 100 or below 0.01 are left out.
4. Timing: a fiscal quarter ending in month m is used for the returns of months
   m+4, m+5 and m+6. At the decision at the end of month t, a stock is eligible
   if it has a filed quarter ending in month t-5, t-4 or t-3 (the latest such
   quarter). A period ending in the first 7 days of a month counts as ending in
   the previous month.
5. Ranking: each stock's signal is compared with the signals of all current
   members whose fiscal quarters ended in the same calendar quarter as its own
   and are on file. Top decile: above the 90th percentile of that group; bottom
   decile: at or below the 10th percentile. If fewer than 100 members of that
   calendar quarter are on file, use the percentiles of the previous calendar
   quarter's group.
6. Weights: long all eligible top-decile stocks, equally weighted, summing to
   +100% of NAV; short all eligible bottom-decile stocks, equally weighted,
   summing to -100% of NAV. If either side is empty, hold only cash.
7. Rebalance at each month-end: recompute eligibility and deciles and reset
   equal weights.

Implementation notes
* q-4 is the filed quarter whose period end is 340 to 390 days before that of q;
  without one the stock has no signal. The signal equals
  (IB_q * S_{q-4} * k / S_q - IB_{q-4}) / A_{q-4}.
* The 100-member minimum counts the members with a computable signal, since the
  percentiles are taken over those. If the previous calendar quarter's group is
  also too small, the stocks concerned are skipped.
* If a stock's latest eligible quarter has no signal, it is left out (no
  fallback to an older quarter).
* Month t is the calendar month of the decision date, also for the engine's
  forced first decision just before the reporting start.
* Percentiles use numpy's default linear interpolation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

SHARE_ITEMS = ("shares_basic", "shares_diluted", "shares")
SPLIT_RATIOS = (1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 15.0, 20.0, 50.0)
SPLIT_TOLERANCE = 0.05
MAX_SHARE_RATIO = 100.0
MIN_SHARE_RATIO = 0.01
YEAR_GAP_DAYS = (340, 390)
EARLY_MONTH_DAYS = 7
OLDEST_LAG_MONTHS = 5
NEWEST_LAG_MONTHS = 3
MIN_GROUP = 100
TOP_PERCENTILE = 90.0
BOTTOM_PERCENTILE = 10.0


def latest_value(values: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Per stock, the value in the latest quarter (lowest row) where ``mask``; else NaN."""
    row = mask.argmax(axis=0)
    picked = values[row, np.arange(values.shape[1])]
    return np.where(mask.any(axis=0), picked, np.nan)


def quarter_signals(accounts: Accounts, names: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """End month (months since 1970-01) and signal, each (quarters back, stocks)."""
    ends = accounts.quarterly("period_end").reindex(columns=names)
    days = np.asarray(ends.to_numpy(), dtype="datetime64[ns]").astype("datetime64[D]")
    known = ~np.isnat(days)
    day_number = np.where(known, days.astype("int64"), np.nan)
    month_start = days.astype("datetime64[M]")
    day_of_month = (days - month_start.astype("datetime64[D]")).astype("int64") + 1
    month = month_start.astype("int64") - (day_of_month <= EARLY_MONTH_DAYS)
    month = np.where(known, month, np.nan)

    # For each quarter q (first axis), find the row of q-4 by its period end.
    gap = day_number[:, None, :] - day_number[None, :, :]
    match = (gap >= YEAR_GAP_DAYS[0]) & (gap <= YEAR_GAP_DAYS[1])
    has_lag = match.any(axis=1)
    lag_row = match.argmax(axis=1)

    def current(item: str) -> np.ndarray:
        return accounts.quarterly(item).reindex(columns=names).to_numpy(dtype=float)

    def year_before(values: np.ndarray) -> np.ndarray:
        return np.where(has_lag, np.take_along_axis(values, lag_row, axis=0), np.nan)

    ib = current("income_before_extraordinary")
    ni = current("net_income")
    ib_before = year_before(ib)
    use_ib = np.isfinite(ib) & np.isfinite(ib_before)
    income = np.where(use_ib, ib, ni)
    income_before = np.where(use_ib, ib_before, year_before(ni))

    shares = np.full(income.shape, np.nan)
    shares_before = np.full(income.shape, np.nan)
    chosen = np.zeros(income.shape, dtype=bool)
    for item in SHARE_ITEMS:
        now = current(item)
        then = year_before(now)
        take = ~chosen & np.isfinite(now) & np.isfinite(then)
        shares = np.where(take, now, shares)
        shares_before = np.where(take, then, shares_before)
        chosen = chosen | take

    assets_before = year_before(current("assets"))

    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = shares / shares_before
        split = np.ones(ratio.shape)
        for k in SPLIT_RATIOS:
            for candidate in (k, 1.0 / k):
                split = np.where(np.abs(ratio / candidate - 1.0) <= SPLIT_TOLERANCE, candidate, split)
        signal = (income * shares_before * split / shares - income_before) / assets_before

    valid = (
        (shares > 0) & (shares_before > 0) & (assets_before > 0)
        & (ratio <= MAX_SHARE_RATIO) & (ratio >= MIN_SHARE_RATIO)
        & np.isfinite(signal)
    )
    return month, np.where(valid, signal, np.nan)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        names = [t for t in accounts.tickers if t in prices.columns]
        if not names:
            return {}
        month, signal = quarter_signals(accounts, names)
        calendar_quarter = np.floor(month / 3.0)

        now = (ctx.date.year - 1970) * 12 + ctx.date.month - 1
        window = (month >= now - OLDEST_LAG_MONTHS) & (month <= now - NEWEST_LAG_MONTHS)
        own_signal = latest_value(signal, window)
        own_quarter = latest_value(calendar_quarter, window)

        def group(quarter: float) -> np.ndarray:
            values = latest_value(signal, calendar_quarter == quarter)
            return values[np.isfinite(values)]

        top = np.zeros(len(names), dtype=bool)
        bottom = np.zeros(len(names), dtype=bool)
        eligible = np.isfinite(own_signal)
        for quarter in np.unique(own_quarter[eligible]):
            peers = group(quarter)
            if len(peers) < MIN_GROUP:
                peers = group(quarter - 1)
            if len(peers) < MIN_GROUP:
                continue
            members = eligible & (own_quarter == quarter)
            top |= members & (own_signal > np.percentile(peers, TOP_PERCENTILE))
            bottom |= members & (own_signal <= np.percentile(peers, BOTTOM_PERCENTILE))

        longs = [t for t, chosen in zip(names, top) if chosen]
        shorts = [t for t, chosen in zip(names, bottom) if chosen]
        if not longs or not shorts:
            return {}
        target = {t: 1.0 / len(longs) for t in longs}
        target.update({t: -1.0 / len(shorts) for t in shorts})
        return target
