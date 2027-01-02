"""Changepoint-filter timing of the value spread.

Paper: Noguer Alonso, M. (2026), "When Does a Changepoint Filter Improve Factor
Forecasts?", Zenodo. doi:10.5281/zenodo.24958420

Rules (meta.json "rules"):
1. Universe: on each month-end, the S&P 500 members of that date with company
   accounts. The traded object is a high-minus-low book-to-market (HML) spread
   built from them, standing in for the French library's U.S. HML factor.
2. Build HML in the French library's way. Portfolios are formed at each end of
   June from the fiscal year that ended in the previous calendar year. Book
   equity = equity + deferred_tax - preferred, with a missing deferred_tax or
   preferred counted as 0; stocks with missing or non-positive book equity are
   left out. Book-to-market divides book equity by market value at the end of
   December of the previous year. Size splits at the members' median June market
   value, and book-to-market at the members' 30th and 70th percentiles. Each of
   the four corner portfolios is value-weighted. HML = half of (small value +
   big value) minus half of (small growth + big growth).
3. Monthly history: on each month-end decision, compute the decimal month-end to
   month-end HML return for every complete month available in the price window,
   ending with the month just finished. Each month uses the portfolios from the
   latest June formation before it. Forecasts use only these returns. If fewer
   than 12 months are available, hold nothing.
4. Segment model: a segment with r past monthly returns y has K = 4 + r,
   m = sum(y)/K, a = 4 + r/2 and b = 0.0027 + (sum(y^2) - K*m^2)/2. Its
   next-return predictive is a Student t with 2a degrees of freedom, location m
   and squared scale b*(1 + 1/K)/a. Its variance is v = b*(1 + 1/K)/(a - 1).
5. Filter with constant hazard h = 1/24. Start at the first month of the history
   with all weight on the new segment (r = 0). For each observed return, multiply
   each component's weight by its predictive density of that return, normalise,
   and raise each age by one. Before the next return, the new segment (r = 0)
   gets weight h and each older age r >= 1 gets its posterior weight times
   (1 - h). No components are pruned.
6. Forecast for the coming month: with weights q over ages, mean
   mbar = sum(q*m) and second moment M2 = sum(q*(v + m^2)).
7. Risk aversion gamma = 5 and cost parameter c = 0.001 set the target
   f* = mbar/(gamma*M2) and a no-trade half-width w = c/(gamma*M2).
8. New position f: clip the previous position into [f* - w, f* + w], then into
   [-1, 1]. The previous position is obtained by running the same rule month by
   month through the available HML history, starting from 0.
9. Hold f times the current HML portfolio: at f = 1 the value leg is long 100% of
   NAV (half small value, half big value) and the growth leg is short 100% of
   NAV. A negative f reverses both legs. Rebalance every month-end; the rest of
   the capital stays in uninvested cash.

Implementation notes
* lookback = 500 sessions, about the most an index universe allows. The window
  therefore holds about 23 monthly returns, and does not grow towards the 33
  mentioned with rule 3.
* Month-end closes are the last session of each month in the window. At the
  engine's forced first decision (not a month-end) the unfinished month is left
  out of the history.
* Market value at an earlier date = current market value * close(then) /
  close(today). For a date before the window, the stock's earliest close in the
  window is used.
* A formation uses the latest reported fiscal year whose period ended in the
  previous calendar year. The "filed" date is not tested: it is the last filing
  of the figures, which later comparatives can move past June.
* The size median is over members with a June market value; the book-to-market
  percentiles are over members with a valid book-to-market. Small is at or below
  the median, growth at or below the 30th percentile, value above the 70th.
* If a corner is empty in some month, the history restarts after that month.
* Value weights use market value at the previous month-end for past returns and
  the current market value for the traded portfolio.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTH = 6
SIZE_QUANTILE = 0.5
LOW_QUANTILE = 0.3
HIGH_QUANTILE = 0.7
LEG_SHARE = 0.5
CORNER_SIGNS = {"small_value": 1.0, "big_value": 1.0, "small_growth": -1.0, "big_growth": -1.0}
MIN_MONTHS = 12
HAZARD = 1.0 / 24.0
PRIOR_K = 4.0
PRIOR_A = 4.0
PRIOR_B = 0.0027
GAMMA = 5.0
COST = 0.001
MAX_POSITION = 1.0
ROUNDING_MARGIN = 1e-9


def _corners(year: int, june_close: pd.Series, december_close: pd.Series, today: pd.Series,
             market_cap: pd.Series, book: pd.DataFrame, fiscal_year: pd.DataFrame) -> dict[str, pd.Series]:
    """Membership of the four corner portfolios formed at the end of June of ``year``."""
    size = market_cap * june_close / today
    december_value = market_cap * december_close / today

    match = (fiscal_year == year - 1).to_numpy()
    latest = book.to_numpy()[match.argmax(axis=0), np.arange(book.shape[1])]
    equity = pd.Series(np.where(match.any(axis=0), latest, np.nan), index=book.columns)
    book_to_market = equity.where(equity > 0) / december_value.where(december_value > 0)

    median = size.quantile(SIZE_QUANTILE)
    small = size <= median
    big = size > median
    growth = book_to_market <= book_to_market.quantile(LOW_QUANTILE)
    value = book_to_market > book_to_market.quantile(HIGH_QUANTILE)
    return {"small_value": small & value, "big_value": big & value,
            "small_growth": small & growth, "big_growth": big & growth}


def _position(returns: list[float]) -> float:
    """Run the changepoint filter and the no-trade band through the history; return f."""
    log_q = np.zeros(1)
    total = np.zeros(1)
    squares = np.zeros(1)
    position = 0.0
    for step in range(len(returns) + 1):
        age = np.arange(len(log_q), dtype=float)
        kappa = PRIOR_K + age
        mean = total / kappa
        a = PRIOR_A + age / 2.0
        b = PRIOR_B + (squares - kappa * mean ** 2) / 2.0
        spread = b * (1.0 + 1.0 / kappa)

        q = np.exp(log_q)
        mean_forecast = float(np.sum(q * mean))
        second_moment = float(np.sum(q * (spread / (a - 1.0) + mean ** 2)))
        target = mean_forecast / (GAMMA * second_moment)
        half_width = COST / (GAMMA * second_moment)
        position = min(max(position, target - half_width), target + half_width)
        position = min(max(position, -MAX_POSITION), MAX_POSITION)
        if step == len(returns):
            break

        y = returns[step]
        df = 2.0 * a
        scale_sq = spread / a
        constant = np.array([math.lgamma((d + 1.0) / 2.0) - math.lgamma(d / 2.0) for d in df])
        log_density = (constant - 0.5 * np.log(df * math.pi * scale_sq)
                       - (df + 1.0) / 2.0 * np.log1p((y - mean) ** 2 / (df * scale_sq)))
        posterior = log_q + log_density
        posterior = posterior - np.logaddexp.reduce(posterior)

        log_q = np.concatenate(([math.log(HAZARD)], math.log(1.0 - HAZARD) + posterior))
        total = np.concatenate(([0.0], total + y))
        squares = np.concatenate(([0.0], squares + y * y))
    return position


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        accounts = ctx.accounts
        if accounts is None:
            return {}
        tickers = prices.columns

        months = prices.index.to_period("M")
        last_rows = ~months.duplicated(keep="last")
        month_end = prices.loc[last_rows].set_axis(months[last_rows], axis=0)
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]

        today = prices.iloc[-1]
        earliest = prices.bfill().iloc[0]
        market_cap = accounts.market_cap.reindex(tickers)
        market_cap = market_cap.where(market_cap > 0)
        book = (accounts.annual("equity").reindex(columns=tickers)
                + accounts.annual("deferred_tax").reindex(columns=tickers).fillna(0.0)
                - accounts.annual("preferred").reindex(columns=tickers).fillna(0.0))
        fiscal_year = accounts.annual("period_end").reindex(columns=tickers).apply(lambda col: col.dt.year)

        def close_at(year: int, month: int) -> pd.Series:
            period = pd.Period(year=year, month=month, freq="M")
            return month_end.loc[period] if period in month_end.index else earliest

        def formation(year: int) -> dict[str, pd.Series]:
            return _corners(year, close_at(year, FORMATION_MONTH), close_at(year - 1, 12),
                            today, market_cap, book, fiscal_year)

        formations: dict[int, dict[str, pd.Series]] = {}
        history: list[float] = []
        for i in range(1, len(month_end)):
            period = month_end.index[i]
            year = period.year if period.month > FORMATION_MONTH else period.year - 1
            if year not in formations:
                formations[year] = formation(year)
            previous = month_end.iloc[i - 1]
            change = month_end.iloc[i] / previous - 1.0
            size = market_cap * previous / today

            hml = 0.0
            complete = True
            for name, sign in CORNER_SIGNS.items():
                members = formations[year][name] & change.notna() & size.notna()
                if not members.any():
                    complete = False
                    break
                corner_return = float((change[members] * size[members]).sum() / size[members].sum())
                hml += sign * LEG_SHARE * corner_return
            if complete:
                history.append(hml)
            else:
                history = []

        if len(history) < MIN_MONTHS:
            return {}

        limit = MAX_POSITION - ROUNDING_MARGIN
        position = min(max(_position(history), -limit), limit)
        if position == 0.0:
            return {}

        date = ctx.date
        formed_this_year = date.month > FORMATION_MONTH or (date.month == FORMATION_MONTH and ctx.is_month_end)
        current = formation(date.year if formed_this_year else date.year - 1)

        target: dict[str, float] = {}
        for name, sign in CORNER_SIGNS.items():
            caps = market_cap[current[name] & market_cap.notna()]
            if caps.empty:
                return {}
            corner_weights = caps / caps.sum() * (sign * LEG_SHARE * position)
            for ticker, weight in corner_weights.items():
                target[ticker] = float(weight)
        return target
