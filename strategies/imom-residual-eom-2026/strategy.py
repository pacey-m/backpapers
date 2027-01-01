"""Prior-month idiosyncratic momentum (three-factor residuals), S&P 500 long-short.

Paper: Eom, C. (2026), "Cross-Sectional Momentum and Idiosyncratic Momentum:
Different Portfolios, Same Phenomenon", Korean Journal of Financial Studies
55(6), 559-634. doi:10.2139/ssrn.7766358

Rules (meta.json "rules"):
1. On the last session of each month, rank the S&P 500 members as of that date
   and hold the resulting portfolio for one month. The month just ended is t-1.
2. A stock is eligible only if at least 50% of the sessions in months t-12 to
   t-1 have a valid, non-zero daily return, and the same holds for month t-1 on
   its own.
3. Among eligible stocks, compute the standard deviation of daily returns over
   months t-12 to t-1 and remove the 5% with the highest values.
4. The formation window is every daily return of month t-1 alone, the month just
   ended (about 21 sessions). No month or day is skipped.
5. For each stock, run an OLS regression with intercept of its daily returns in
   the formation window on three daily factors over the same days: market = SPY
   return, size = IWM return minus SPY return, value = IWD return minus IWF
   return (ETF proxies are our choice). The residual is the actual return minus
   the fitted return, including the intercept.
6. The score is the geometric compounding of those daily residuals over the
   formation window: the product of (1 + residual) minus 1. The residuals are not
   divided by their standard deviation.
7. Sort the stocks by score into ten groups. Buy the highest tenth with equal
   weights summing to +100% of NAV and short the lowest tenth with equal weights
   summing to -100% of NAV. All other stocks and the four factor ETFs have zero
   weight. Positions stay until the next month-end.

Implementation notes
* Month t-1 is the calendar month of the decision date, including that date.
  Months t-12 to t-1 are the 12 calendar months ending with it. The first return
  of a month is measured from the last close of the previous month. (At the
  engine's one forced initial decision, which is not a month-end, the month to
  date is used.)
* Returns are simple daily returns. Missing prices are not forward-filled.
* The volatility screen removes stocks above the 95th percentile of the eligible
  cross-section.
* Each regression uses the days on which both the stock and all factor returns
  exist, and needs at least 10 of them.
* The intercept is part of the fitted value, so the residuals sum to zero; the
  compounded product is intended.
* Each leg holds floor(N / 10) stocks, where N is the number of stocks that pass
  the screens and have a score. Ties are broken by ticker.
* If the window does not cover months t-12 to t-1, or a leg would be empty, all
  weights are zero.
* lookback = 280 sessions covers 12 calendar months plus the preceding close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FACTOR_TICKERS = ["SPY", "IWM", "IWD", "IWF"]
SCREEN_MONTHS = 12
MIN_VALID_SHARE = 0.50
VOL_QUANTILE = 0.95
MIN_REGRESSION_DAYS = 10
GROUPS = 10


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "IWM", "IWD", "IWF"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        current = months[-1]
        first = current - (SCREEN_MONTHS - 1)
        # A row before month t-12 is needed for that month's first return.
        if months[0] >= first:
            return {}

        returns = prices / prices.shift(1) - 1.0
        stocks = sorted(c for c in prices.columns if c not in FACTOR_TICKERS)
        year = returns.loc[months >= first, stocks]
        month = returns.loc[months == current]

        # Data-validity screens, then the volatility screen.
        year_share = (year.notna() & (year != 0.0)).mean()
        month_stocks = month[stocks]
        month_share = (month_stocks.notna() & (month_stocks != 0.0)).mean()
        eligible = (year_share >= MIN_VALID_SHARE) & (month_share >= MIN_VALID_SHARE)
        vol = year.loc[:, eligible[eligible].index].std().dropna()
        if vol.empty:
            return {}
        kept = vol[vol <= vol.quantile(VOL_QUANTILE)].index

        factors = np.column_stack([
            np.ones(len(month)),
            month["SPY"].to_numpy(dtype=float),
            (month["IWM"] - month["SPY"]).to_numpy(dtype=float),
            (month["IWD"] - month["IWF"]).to_numpy(dtype=float),
        ])
        factor_ok = np.isfinite(factors).all(axis=1)

        scores: dict[str, float] = {}
        for ticker in kept:
            y = month[ticker].to_numpy(dtype=float)
            rows = factor_ok & np.isfinite(y)
            if int(rows.sum()) < MIN_REGRESSION_DAYS:
                continue
            x = factors[rows]
            beta = np.linalg.lstsq(x, y[rows], rcond=None)[0]
            residual = y[rows] - x @ beta
            scores[ticker] = float(np.prod(1.0 + residual) - 1.0)

        leg = len(scores) // GROUPS
        if leg == 0:
            return {}
        # Index is in ticker order, and the stable sort keeps it for ties.
        ranked = pd.Series(scores, dtype=float).sort_index().sort_values(kind="mergesort")
        weight = 1.0 / leg
        target = {ticker: -weight for ticker in ranked.index[:leg]}
        target.update({ticker: weight for ticker in ranked.index[-leg:]})
        return target
