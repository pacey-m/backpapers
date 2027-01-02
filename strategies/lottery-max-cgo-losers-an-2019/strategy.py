"""Lottery anomaly among capital-loss stocks (MAX long-short).

Paper: An, L., Wang, H., Wang, J. and Yu, J. (2019), "Lottery-Related Anomalies:
The Role of Reference-Dependent Preferences", Management Science.
doi:10.1287/mnsc.2018.3205

Rules (meta.json "rules"):
1. On the last session of each month, start from the S&P 500 members on that
   date. A stock is eligible if its close is at least $5, its most recently filed
   book equity (the 'equity' item) is zero or positive, and it has at least 10
   daily returns in the month just ending. Stocks with missing equity are left out.
2. For each eligible stock, build weekly data from calendar weeks. The weekly
   price P is the last close of the week. The weekly turnover V is the shares
   traded in the week divided by shares outstanding (value traded over market
   value), limited to the range 0 to 1.
3. Let week t be the week that contains the decision date. The reference price is
   the sum over n = 1 to N of w_n * P(t-n), divided by the sum of the w_n. Here
   w_n = V(t-n) times the product over tau = 1 to n-1 of (1 - V(t-n+tau)). N is
   260 weeks, or all the weeks available if fewer, and a stock needs at least 150
   weeks with data.
4. The capital gains overhang is CGO = (P(t-1) - reference price) / P(t-1).
   P(t-1) is the close of the week before the decision week, so the decision
   week's own price and volume are not used.
5. MAX is the largest single daily close-to-close return of the stock within the
   month just ending.
6. Among all eligible stocks with both values, sort independently into quintiles
   by CGO and into quintiles by MAX, using this universe's own breakpoints.
7. Take only the lowest CGO quintile (largest paper losses). Go long its stocks
   that are also in the lowest MAX quintile and short its stocks that are also in
   the highest MAX quintile. Each side is weighted by market value at the decision
   date. The long side totals +100% of NAV and the short side -100%. If either
   side is empty, hold no position that month.
8. Hold the portfolio for one month and rebuild it at the next month-end, with no
   stops or other filters.

Implementation notes
* expanding = True: the reference price uses up to 260 weeks of all the history
  so far. lookback = 750 sessions covers the 150-week minimum plus the decision
  week.
* Calendar weeks run Monday to Sunday.
* Shares outstanding are known only at the decision date: market value / latest
  close. This count is applied to past split-adjusted volume.
* ctx.accounts.market_cap is the whole company for each share class. It is used
  as it is, both for turnover and for value weights.
* A week with a missing price or volume has V = 0 in the survival product, gets no
  weight and does not count towards the 150 weeks.
* Book equity is the latest quarterly or annual 'equity' figure, whichever has
  the later period end.
* Quintiles are percentile ranks (rank / count): lowest <= 0.2, highest > 0.8.
  Ties are broken by ticker.
* The engine's forced first decision may not be a month-end. The month to date
  then stands in for the month just ending (no position if it has fewer than 10
  returns).
* Each side is scaled by a hair under 1 so that rounding cannot push gross
  exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_PRICE = 5.0
MIN_DAILY_RETURNS = 10
MAX_WEEKS = 260
MIN_WEEKS = 150
LOW_CUT = 0.2
HIGH_CUT = 0.8
SIDE = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 750
    expanding = True
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        tickers = prices.columns
        close = prices.iloc[-1]
        cap = ctx.accounts.market_cap.reindex(tickers)
        cap = cap.where(cap > 0.0)

        weeks = prices.index.to_period("W")
        weekly_price = prices.groupby(weeks).last()
        weekly_volume = ctx.bars["volume"].groupby(weeks).sum(min_count=1)
        if len(weekly_price) <= MIN_WEEKS:
            return {}

        # Completed weeks before the decision week, oldest first.
        shares = cap / close.where(close > 0.0)
        past_price = weekly_price.iloc[:-1].iloc[-MAX_WEEKS:]
        past_volume = weekly_volume.iloc[:-1].iloc[-MAX_WEEKS:]
        cgo = self._overhang(past_price, past_volume.div(shares, axis=1))

        returns = prices / prices.shift(1) - 1.0
        month = returns.loc[returns.index.to_period("M") == ctx.date.to_period("M")]
        max_return = month.max()

        equity = self._book_equity(ctx).reindex(tickers)
        eligible = (close >= MIN_PRICE) & (equity >= 0.0) & (month.count() >= MIN_DAILY_RETURNS)

        data = pd.DataFrame({"cgo": cgo, "max": max_return}).loc[eligible].dropna().sort_index()
        if data.empty:
            return {}
        cgo_rank = data["cgo"].rank(method="first", pct=True)
        max_rank = data["max"].rank(method="first", pct=True)
        losers = cgo_rank <= LOW_CUT
        long_names = data.index[losers & (max_rank <= LOW_CUT)]
        short_names = data.index[losers & (max_rank > HIGH_CUT)]
        if len(long_names) == 0 or len(short_names) == 0:
            return {}

        long_cap = cap[long_names]
        short_cap = cap[short_names]
        result = {t: float(SIDE * long_cap[t] / long_cap.sum()) for t in long_names}
        result.update({t: float(-SIDE * short_cap[t] / short_cap.sum()) for t in short_names})
        return result

    def _overhang(self, price: pd.DataFrame, turnover: pd.DataFrame) -> pd.Series:
        """CGO per stock from completed weeks (rows oldest first, last row = week t-1)."""
        p = price.to_numpy(dtype=float)
        v = np.clip(turnover.reindex(columns=price.columns).to_numpy(dtype=float), 0.0, 1.0)
        valid = np.isfinite(p) & np.isfinite(v)
        v = np.where(valid, v, 0.0)

        # survival[i] = product of (1 - V) over all weeks more recent than week i
        survival = np.ones_like(v)
        survival[:-1] = np.cumprod((1.0 - v[1:])[::-1], axis=0)[::-1]
        w = v * survival

        total = w.sum(axis=0)
        weighted = (w * np.where(valid, p, 0.0)).sum(axis=0)
        enough = (valid.sum(axis=0) >= MIN_WEEKS) & (total > 0.0)
        reference = np.divide(weighted, total, out=np.full(total.shape, np.nan), where=enough)

        last = np.where(p[-1] > 0.0, p[-1], np.nan)
        return pd.Series((last - reference) / last, index=price.columns)

    def _book_equity(self, ctx: Context) -> pd.Series:
        """Filed 'equity' with the latest period end, quarterly or annual."""
        accounts = ctx.accounts
        quarterly = accounts.quarterly("equity").iloc[0]
        annual = accounts.annual("equity").iloc[0]
        quarterly_end = accounts.quarterly("period_end").iloc[0]
        annual_end = accounts.annual("period_end").iloc[0]
        use_annual = annual.notna() & (quarterly.isna() | (annual_end > quarterly_end))
        return quarterly.where(~use_annual, annual)
