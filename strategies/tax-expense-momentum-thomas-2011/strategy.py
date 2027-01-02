"""Tax expense momentum.

Paper: Thomas, J. K. and Zhang, F. (2011), "Tax Expense Momentum", Journal of
Accounting Research. doi:10.1111/j.1475-679x.2011.00409.x

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on the decision date, using only what each
   company had filed before that date. Decide on the last session of every
   month M.
2. Signal for fiscal quarter q: dT = (income_tax_q / N_q - income_tax_(q-4) /
   N_(q-4)) / (assets_(q-4) / N_(q-4)). Quarter q-4 is the same fiscal quarter
   one year earlier. N is the basic share count used for earnings per share
   (shares_basic; if missing, shares_diluted, then shares, using the same item
   in both quarters) (our choice of fallback). Skip the stock if income_tax for
   q or q-4, a positive share count for q or q-4, or positive assets for q-4 is
   missing. Negative or zero tax expense is kept as reported.
3. Both quarters' per-share figures must be on the same stock-split basis. If the
   share counts are not already restated for splits, compute r = N_q / N_(q-4).
   If r is within 5% of a split factor k (1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20,
   25, 50 or the inverse of any of these), multiply N_(q-4) by k before
   computing dT (our choice of detection method).
4. Timing: let t be the calendar month in which fiscal quarter q ends (period end
   rounded to the nearest month-end, our choice). The stock is eligible for the
   months t+4, t+5 and t+6. So at the end of month M, use for each member the
   quarter whose t is M-3, M-4 or M-5. A stock with no such filed quarter, or no
   valid dT for it, is not held.
5. Ranking: sort into ten deciles on dT within the calendar quarter in which the
   fiscal quarter ends. The comparison group for a stock is all current members
   with a valid dT for a fiscal quarter ending in that same calendar quarter and
   filed before the decision date (our choice to use only filings already
   available). Decile 10 holds the highest values of dT and decile 1 the lowest.
6. Positions: go long every eligible stock in decile 10 and short every eligible
   stock in decile 1, pooling the eligible quarter-end months (M-3, M-4, M-5).
   All other stocks get zero weight.
7. Weights: equal within each leg (our choice to pool the monthly cohorts and
   reset to equal weight each month-end). The long leg totals +100% of NAV and
   the short leg -100% of NAV. If either leg has fewer than ten stocks, hold no
   positions.

Implementation notes
* Period-end rounding: a period ending on day 1-15 belongs to the previous month,
  otherwise to its own month. The calendar quarter of rule 5 uses this month.
* Quarter q-4 is matched by period end, 350 to 380 days before that of q (the
  closest to 365 days), not by row position.
* ctx.accounts.quarterly() is taken to give single fiscal quarters, so no
  year-to-date figures are differenced here.
* A fourth quarter without its own basic share count uses the fiscal-year basic
  count (the annual row with the same period end), before the other fallbacks.
* The split test of rule 3 is applied to every pair: counts already restated
  have a ratio near 1, which matches no split factor.
* Deciles: rank with ties averaged, decile = ceil(10 * rank / n).
* If a member has two quarters in the eligible months, or in one calendar
  quarter, the latest is used.
* The decision date's own month is M (also at the forced first decision).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

MIN_GAP_DAYS = 350
MAX_GAP_DAYS = 380
YEAR_DAYS = 365
ROUND_DOWN_DAY = 15
SPLITS = (1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 15.0, 20.0, 25.0, 50.0)
SPLIT_FACTORS = SPLITS + tuple(1.0 / k for k in SPLITS)
SPLIT_TOLERANCE = 0.05
NEWEST_LAG = 3   # t = M-3 ...
OLDEST_LAG = 5   # ... to M-5
DECILES = 10
MIN_LEG = 10


def _quarterly_signal(a: Accounts) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """dT, rounded period-end month and a known-date flag, each (quarters back, tickers)."""
    end = a.quarterly("period_end").to_numpy().astype("datetime64[D]")
    known = ~np.isnat(end)
    days = np.where(known, end.astype("int64"), np.nan)
    month_start = end.astype("datetime64[M]")
    day_of_month = (end - month_start.astype("datetime64[D]")).astype("int64") + 1
    month = np.where(known, month_start.astype("int64") - (day_of_month <= ROUND_DOWN_DAY), 0)

    # Row of the same fiscal quarter one year earlier, matched by period end.
    gap = days[:, None, :] - days[None, :, :]
    match = (gap >= MIN_GAP_DAYS) & (gap <= MAX_GAP_DAYS)
    prior_row = np.where(match, np.abs(gap - YEAR_DAYS), np.inf).argmin(axis=1)
    has_prior = match.any(axis=1)

    tax = a.quarterly("income_tax").to_numpy(dtype=float)
    assets = a.quarterly("assets").to_numpy(dtype=float)
    tax_prior = np.take_along_axis(tax, prior_row, axis=0)
    assets_prior = np.take_along_axis(assets, prior_row, axis=0)

    basic = a.quarterly("shares_basic").to_numpy(dtype=float)
    year_end = a.annual("period_end").to_numpy().astype("datetime64[D]")
    year_basic = a.annual("shares_basic").to_numpy(dtype=float)
    for row in range(year_end.shape[0]):
        fill = (end == year_end[row]) & ~(basic > 0)
        basic = np.where(fill, year_basic[row], basic)

    n_now = np.full(tax.shape, np.nan)
    n_prior = np.full(tax.shape, np.nan)
    for counts in (basic,
                   a.quarterly("shares_diluted").to_numpy(dtype=float),
                   a.quarterly("shares").to_numpy(dtype=float)):
        counts_prior = np.take_along_axis(counts, prior_row, axis=0)
        use = np.isnan(n_now) & (counts > 0) & (counts_prior > 0)
        n_now = np.where(use, counts, n_now)
        n_prior = np.where(use, counts_prior, n_prior)

    ratio = n_now / n_prior
    restated_prior = n_prior
    for factor in SPLIT_FACTORS:
        is_split = np.abs(ratio / factor - 1.0) <= SPLIT_TOLERANCE
        restated_prior = np.where(is_split, n_prior * factor, restated_prior)

    assets_prior = np.where(assets_prior > 0, assets_prior, np.nan)
    signal = (tax * restated_prior / n_now - tax_prior) / assets_prior
    signal = np.where(known & has_prior & np.isfinite(signal), signal, np.nan)
    return signal, month, known


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        if accounts is None:
            return {}
        signal, month, known = _quarterly_signal(accounts)
        tickers = np.array(accounts.tickers, dtype=object)
        columns = np.arange(len(tickers))

        # Each member's quarter ending in month M-3, M-4 or M-5.
        now = (ctx.date.year - 1970) * 12 + ctx.date.month - 1
        in_window = known & (month >= now - OLDEST_LAG) & (month <= now - NEWEST_LAG)
        row = in_window.argmax(axis=0)
        own_signal = signal[row, columns]
        eligible = in_window.any(axis=0) & np.isfinite(own_signal)
        own_quarter = month[row, columns] // 3

        longs: list[str] = []
        shorts: list[str] = []
        for quarter in np.unique(own_quarter[eligible]):
            in_quarter = np.isfinite(signal) & (month // 3 == quarter)
            filed = in_quarter.any(axis=0)
            latest = in_quarter.argmax(axis=0)
            group = pd.Series(signal[latest[filed], columns[filed]], index=tickers[filed])
            decile = np.ceil(group.rank(method="average") * DECILES / len(group))

            targets = tickers[eligible & (own_quarter == quarter)]
            chosen = decile.reindex(targets)
            longs += list(chosen.index[chosen == DECILES])
            shorts += list(chosen.index[chosen == 1])

        longs = sorted(t for t in longs if t in prices.columns)
        shorts = sorted(t for t in shorts if t in prices.columns)
        if len(longs) < MIN_LEG or len(shorts) < MIN_LEG:
            return {}
        weights = {t: 1.0 / len(longs) for t in longs}
        weights.update({t: -1.0 / len(shorts) for t in shorts})
        return weights
