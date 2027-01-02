"""Bankruptcy-risk spread among S&P 500 stocks held at a loss (O-score).

Paper: An, L., Wang, H., Wang, J. and Yu, J. (2019), "Lottery-Related Anomalies:
The Role of Reference-Dependent Preferences", Management Science.
doi:10.1287/mnsc.2018.3205

Rules (meta.json "rules"):
1. Decide on the last session of each month. Start from that date's S&P 500
   members. A stock is eligible only if its close is at least 5 dollars, it has
   at least 10 daily returns in that month, and the book equity in its current
   annual report is zero or positive.
2. Weekly data: a week ends on its last session, and its price is the close of
   that session. Weekly turnover is the shares traded in the week divided by the
   shares outstanding (equivalently, value traded over market value). Where a
   historical share count is not available, use the latest one known at the
   decision date.
3. Reference price for week t (the week ending on the decision date): a weighted
   average of the week-end closes P(t-n) for n = 1 to 260. The weight of week
   t-n is its turnover V(t-n) multiplied by the product of (1 - V(t-n+j)) for
   j = 1 to n-1. Divide the weights by their sum so that they add to one.
   Require at least 150 weeks with data in this window; a shorter history than
   260 weeks uses all weeks available.
4. Capital gains overhang (CGO) = (P(t-1) - reference price for week t) /
   P(t-1), where P(t-1) is the close of the last week before week t. The value
   for the week ending on the decision date is the month's CGO.
5. Ohlson O-score from annual accounts = -1.32 - 0.407 ln(assets)
   + 6.03 liabilities/assets - 1.43 (current_assets - current_liabilities)/assets
   + 0.076 current_liabilities/current_assets - 2.37 net_income/assets - 1.72 X
   - 1.83 operating_cash_flow/liabilities
   - 0.521 (NI - NIprev)/(|NI| + |NIprev|) + 0.285 Y. X is 1 if liabilities
   exceed assets, else 0. Y is 1 if net income was negative in both of the last
   two fiscal years, else 0. NI and NIprev are net income of the latest and the
   previous fiscal year. Ranking on O gives the same groups as ranking on the
   bankruptcy probability. The price-level deflator of assets is left out, and
   operating cash flow stands for funds from operations.
6. Use the latest fiscal year filed with the SEC before the decision date, with a
   period end no more than 18 months old. If liabilities is missing, use
   assets - equity - minority_interest, taking minority_interest as 0 when
   absent. A stock missing any other needed item, or with non-positive assets,
   liabilities or current_assets, gets no O-score and is left out. If NI and
   NIprev are both zero, the change term is 0.
7. Among eligible stocks that have both a CGO and an O-score, sort independently
   into CGO quintiles and into O-score quintiles, with breakpoints taken over all
   these stocks.
8. Within the lowest CGO quintile (largest losses), buy the stocks in the lowest
   O-score quintile with total weight +100% of NAV and short those in the highest
   O-score quintile with total weight -100% of NAV. Each leg is weighted by
   market value on the decision date. Hold until the next month-end rebalance.
   If either leg has no stocks, hold cash.

Implementation notes
* Weeks are calendar weeks. The week containing the decision date is week t, even
  if partial; it enters neither the reference price nor P(t-1).
* Share counts on the same split basis as the volume are not available for past
  weeks, so every week uses market value / close at the decision date. Weekly
  turnover is clipped to [0, 1].
* A week without a closing price or any volume gets zero weight, does not reduce
  the survival product and does not count towards the 150 weeks.
* expanding = True, so the reference price uses every week available up to 260.
  lookback (about 150 weeks plus the current one) is what the first decision needs.
* Quintiles are formed on ranks, ties broken by ticker order.
* Market value is ctx.accounts.market_cap (the whole company for each share class).
* Each leg is scaled by 1 - 1e-9 so that rounding cannot push gross exposure
  above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_PRICE = 5.0
MIN_RETURNS = 10
REF_WEEKS = 260
MIN_WEEKS = 150
MAX_REPORT_AGE_MONTHS = 18
GROUPS = 5
LEG_WEIGHT = 1.0 - 1e-9


def capital_gains_overhang(
    close: np.ndarray, volume: np.ndarray, shares: np.ndarray, week_ids: np.ndarray
) -> np.ndarray:
    """CGO of each column for the week of the last row (NaN where it cannot be computed)."""
    n_rows, n_stocks = close.shape
    ends = np.flatnonzero(week_ids[1:] != week_ids[:-1])  # last row of each week before week t
    if len(ends) < MIN_WEEKS:
        return np.full(n_stocks, np.nan)
    starts = np.concatenate(([0], ends[:-1] + 1))
    ends, starts = ends[-REF_WEEKS:], starts[-REF_WEEKS:]

    total_volume = np.zeros((n_rows + 1, n_stocks))
    total_volume[1:] = np.cumsum(np.nan_to_num(volume), axis=0)
    observed = np.zeros((n_rows + 1, n_stocks))
    observed[1:] = np.cumsum(~np.isnan(volume), axis=0)

    # Newest week (t-1) first.
    week_volume = (total_volume[ends + 1] - total_volume[starts])[::-1]
    has_volume = (observed[ends + 1] - observed[starts])[::-1] > 0
    price = close[ends][::-1]

    known_shares = np.isfinite(shares) & (shares > 0)
    valid = has_volume & ~np.isnan(price) & known_shares
    turnover = np.where(valid, week_volume / np.where(known_shares, shares, 1.0), 0.0)
    turnover = np.clip(turnover, 0.0, 1.0)

    survival = np.ones_like(turnover)
    survival[1:] = np.cumprod(1.0 - turnover[:-1], axis=0)
    weight = turnover * survival
    total = weight.sum(axis=0)
    reference = (weight * np.nan_to_num(price)).sum(axis=0) / np.where(total > 0, total, 1.0)

    previous = price[0]
    usable = (valid.sum(axis=0) >= MIN_WEEKS) & (total > 0) & (previous > 0)
    return np.where(usable, (previous - reference) / np.where(usable, previous, 1.0), np.nan)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 730
    expanding = True
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        tickers = prices.columns
        close = prices.to_numpy(dtype=float)
        volume = ctx.bars["volume"].to_numpy(dtype=float)
        last_close = close[-1]
        market_cap = accounts.market_cap.reindex(tickers).astype(float)

        # Capital gains overhang from weekly prices and turnover.
        index = prices.index
        week_ids = (index - pd.to_timedelta(index.day_of_week, unit="D")).normalize().to_numpy()
        shares = market_cap.to_numpy() / np.where(last_close > 0, last_close, np.nan)
        cgo = pd.Series(capital_gains_overhang(close, volume, shares, week_ids), index=tickers)

        # Annual accounts: row 0 = latest fiscal year, row 1 = the year before.
        def item(name: str, year: int = 0) -> pd.Series:
            return accounts.annual(name).loc[year].reindex(tickers).astype(float)

        period_end = accounts.annual("period_end").loc[0].reindex(tickers)
        fresh = period_end >= ctx.date - pd.DateOffset(months=MAX_REPORT_AGE_MONTHS)

        assets = item("assets")
        equity = item("equity")
        liabilities = item("liabilities").fillna(assets - equity - item("minority_interest").fillna(0.0))
        current_assets = item("current_assets")
        current_liabilities = item("current_liabilities")
        income = item("net_income")
        income_prev = item("net_income", 1)
        cash_flow = item("operating_cash_flow")

        valid = fresh & (assets > 0) & (liabilities > 0) & (current_assets > 0)
        safe_assets = assets.where(assets > 0)
        safe_liabilities = liabilities.where(liabilities > 0)
        safe_current = current_assets.where(current_assets > 0)
        scale = income.abs() + income_prev.abs()
        change = ((income - income_prev) / scale.where(scale > 0)).where(scale != 0, 0.0)
        insolvent = (liabilities > assets).astype(float)
        two_losses = ((income < 0) & (income_prev < 0)).astype(float)

        o_score = (
            -1.32
            - 0.407 * np.log(safe_assets)
            + 6.03 * liabilities / safe_assets
            - 1.43 * (current_assets - current_liabilities) / safe_assets
            + 0.076 * current_liabilities / safe_current
            - 2.37 * income / safe_assets
            - 1.72 * insolvent
            - 1.83 * cash_flow / safe_liabilities
            - 0.521 * change
            + 0.285 * two_losses
        ).where(valid)

        # Eligibility: price, daily returns in the decision month, book equity.
        in_month = np.asarray((index.year == ctx.date.year) & (index.month == ctx.date.month))
        priced = ~np.isnan(close)
        has_return = priced[1:] & priced[:-1]
        n_returns = has_return[in_month[1:]].sum(axis=0)
        eligible = (
            pd.Series((last_close >= MIN_PRICE) & (n_returns >= MIN_RETURNS), index=tickers)
            & fresh
            & (equity >= 0)
            & (market_cap > 0)
        )

        table = pd.DataFrame({"cgo": cgo, "o": o_score, "cap": market_cap})[eligible]
        table = table.replace([np.inf, -np.inf], np.nan).dropna().sort_index()
        count = len(table)
        if count == 0:
            return {}

        cgo_group = (table["cgo"].rank(method="first").astype(int) - 1) * GROUPS // count
        o_group = (table["o"].rank(method="first").astype(int) - 1) * GROUPS // count
        losers = cgo_group == 0
        long_caps = table.loc[losers & (o_group == 0), "cap"]
        short_caps = table.loc[losers & (o_group == GROUPS - 1), "cap"]
        if long_caps.empty or short_caps.empty:
            return {}

        target: dict[str, float] = {}
        for ticker, weight in (long_caps / long_caps.sum()).items():
            target[ticker] = float(weight) * LEG_WEIGHT
        for ticker, weight in (short_caps / short_caps.sum()).items():
            target[ticker] = -float(weight) * LEG_WEIGHT
        return target
