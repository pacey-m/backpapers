"""Capital gains overhang spread in S&P 500 stocks.

Paper: An, L., Wang, H., Wang, J. and Yu, J. (2020), "Lottery-Related Anomalies:
The Role of Reference-Dependent Preferences", Management Science.
doi:10.1287/mnsc.2018.3205

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date.
   Keep those with non-negative book equity (equity minus preferred stock,
   preferred counted as zero if missing, from the latest annual report filed
   before the date; exclude if equity is missing) (our choice of definition and
   timing), a close of at least $5, at least 10 daily returns within that month,
   and an available market value.
2. Build weekly data for each stock over calendar weeks: the weekly price is the
   last adjusted close of the week, and weekly turnover is the week's total share
   volume divided by shares outstanding (market value divided by close). Limit
   weekly turnover to between 0 and 1 (our choice).
3. Let week t be the calendar week containing the month-end decision date (it may
   be a partial week). The reference price is a weighted average of the weekly
   prices P(t-n), n = 1 to 260. The raw weight of week t-n is its turnover V(t-n)
   times the product of (1 - V) over all later weeks t-n+1 through t-1 (an empty
   product, equal to 1, for n = 1). Divide the weights by their sum so they add
   to one.
4. A stock needs at least 150 weeks with both a price and a volume among the 260
   weeks before week t. Weeks with missing data get no weight and do not reduce
   the weight of older weeks (our choice).
5. Capital gains overhang (CGO) = (P(t-1) - reference price) / P(t-1), where
   P(t-1) is the weekly price of the week before the decision week. The decision
   week's own price and volume are not used.
6. Rank all eligible stocks with a CGO value into five equal-sized groups
   (quintiles of the eligible S&P 500 members).
7. Go long the top CGO quintile and short the bottom CGO quintile. Within each
   leg, weight stocks in proportion to market value on the decision date. The
   long weights sum to +100% of NAV and the short weights to -100% (gross
   exposure 200%). All other stocks get zero weight.
8. Hold the positions for one month and re-form both legs at the next month-end.
   Before any stock has 150 weeks of history, stay entirely in cash.

Implementation notes
* expanding = True gives every session since the price history begins; only the
  260 calendar weeks before week t are used. lookback = 755 sessions (about 150
  weeks plus the decision week) is what the first decision needs.
* Shares outstanding for all past weeks are those implied on the decision date
  (market value / close). Volume is already in today's share terms.
* Market value is for the whole company, also for each of its share classes; each
  ticker is treated as its own stock.
* Each quintile at the ends holds floor(N / 5) names; ties are broken by ticker.
* The engine's one forced first decision may not be a month-end. It then forms the
  portfolio as of the previous month-end (prices and volume up to that session),
  with market value and book equity as known on the decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_WEEKS = 260
MIN_WEEKS = 150
MIN_PRICE = 5.0
MIN_RETURNS = 10
GROUPS = 5


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 755
    expanding = True
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        volume = ctx.bars["volume"]
        cap = accounts.market_cap.reindex(prices.columns)
        cap = cap.where(cap > 0.0)
        shares = cap / prices.iloc[-1]

        months = prices.index.to_period("M")
        if not ctx.is_month_end:
            completed = months < months[-1]
            prices, volume, months = prices.loc[completed], volume.loc[completed], months[completed]

        weeks = prices.index.to_period("W")
        weekly_price = prices.groupby(weeks).last()
        if len(weekly_price) <= MIN_WEEKS:
            return {}
        weekly_volume = volume.groupby(weeks).sum(min_count=1)
        turnover = (weekly_volume / shares).clip(lower=0.0, upper=1.0)

        # The weeks before week t (the last row), oldest first.
        past_price = weekly_price.iloc[-(WINDOW_WEEKS + 1):-1].to_numpy(dtype=float)
        past_turnover = turnover.iloc[-(WINDOW_WEEKS + 1):-1].to_numpy(dtype=float)
        valid = np.isfinite(past_price) & np.isfinite(past_turnover)

        # Newest first (n = 1, 2, ...); missing weeks have V = 0.
        v = np.where(valid, past_turnover, 0.0)[::-1]
        p = np.where(valid, past_price, 0.0)[::-1]
        survival = np.ones_like(v)
        survival[1:] = np.cumprod(1.0 - v[:-1], axis=0)
        raw = v * survival
        total = raw.sum(axis=0)
        reference = np.divide((raw * p).sum(axis=0), total, out=np.full(total.shape, np.nan), where=total > 0.0)
        previous = past_price[-1]
        cgo = pd.Series((previous - reference) / previous, index=prices.columns)

        equity = accounts.annual("equity").loc[0].reindex(prices.columns)
        preferred = accounts.annual("preferred").loc[0].reindex(prices.columns).fillna(0.0)
        recent = prices.iloc[-30:]
        daily = recent / recent.shift(1) - 1.0
        return_count = daily.loc[months[-len(recent):] == months[-1]].count()

        eligible = (
            (equity - preferred >= 0.0)
            & (prices.iloc[-1] >= MIN_PRICE)
            & (return_count >= MIN_RETURNS)
            & cap.notna()
            & (valid.sum(axis=0) >= MIN_WEEKS)
        )
        ranked = cgo[eligible].dropna().sort_index().sort_values(kind="stable")
        size = len(ranked) // GROUPS
        if size == 0:
            return {}

        long_cap = cap[ranked.index[-size:]]
        short_cap = cap[ranked.index[:size]]
        target = {t: float(w) for t, w in (long_cap / long_cap.sum()).items()}
        target.update({t: -float(w) for t, w in (short_cap / short_cap.sum()).items()})
        return target
