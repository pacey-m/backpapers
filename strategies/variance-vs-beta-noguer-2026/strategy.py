"""Low-variance spread minus low-beta spread.

Paper: Noguer Alonso, M. (2026), "Low Risk, Momentum and the Choice of
Benchmark". doi:10.5281/zenodo.25396173

Rules (meta.json "rules"):
1. Decide on the last session of each month and trade at the next close. The
   stock universe is drawn from the S&P 500 members. SPY serves only as the
   market return for beta and always has weight 0.
2. Beta signal, computed once a year at the last session of each June: regress
   each member's monthly returns (month-end adjusted close to month-end adjusted
   close) on SPY's monthly returns, with an intercept, over up to the latest 60
   months ending that June, requiring at least 24 monthly observations. SPY and
   raw rather than excess returns are our choice.
3. Beta deciles, formed only at that June month-end: rank the members on that
   date that have a valid beta and a market value into ten equal-count deciles
   (breakpoints from S&P 500 members, our choice). Decile membership stays fixed
   until the next June ranking. A stock that leaves the index is dropped from its
   decile, and a stock that joins is not added until the next June (our choice).
4. Variance signal, refreshed every month: for each member on the decision date,
   compute the variance of daily returns over the latest 60 sessions up to and
   including that date, requiring at least 20 valid returns.
5. Variance deciles, re-formed every month: rank the current members that have a
   valid variance and a market value into ten equal-count deciles (breakpoints
   from S&P 500 members, our choice).
6. Each spread is long its lowest decile and short its highest decile: the
   variance spread V on variance and the beta spread B on beta. Inside each
   extreme decile, weight stocks by their market value on the decision date
   (reset every month), so that each decile's weights sum to 1.
7. The target portfolio is the variance spread less the beta spread, scaled by
   one half to fit the leverage limit (our choice): stock weight =
   0.5 x (lowest-variance weight - highest-variance weight)
   - 0.5 x (lowest-beta weight - highest-beta weight). Weights of a stock
   appearing in several deciles are netted, so the portfolio is dollar-neutral
   with gross exposure of at most 2. No beta re-scaling, volatility scaling or
   stop is applied.
8. Hold no positions, in either spread, until the first June beta ranking with at
   least 24 months of returns exists.

Implementation notes
* Limitation on rule 3: the engine does not expose the members of an earlier date
  and a strategy keeps no state between calls. The June ranking is therefore
  rebuilt at every decision: betas use prices up to that June only, but the
  stocks ranked are the members on the decision date that have a valid June beta
  and a market value on the decision date. At a June month-end this is the rule
  as written. In other months, stocks that joined since June are included, and
  the decile breakpoints can move as membership and market values change.
* The latest June ranking is this year's from the June month-end onward, and last
  year's before it (including the forced first decision, if it falls mid-June).
* ``expanding = True`` because the June window (60 months ending up to 11 months
  before the decision) reaches back as far as the history goes.
* Monthly returns use the last available close of each calendar month, with no
  filling over missing months. Each stock is paired with SPY on the months where
  the stock has a return.
* Variance is the sample variance of simple daily returns.
* Deciles are rank-based bins of about n/10, ties broken by ticker. Each sort is
  ranked over its own valid set.
* Nothing is held unless at least 100 members have a valid June beta and a market
  value.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
BETA_MONTHS = 60
MIN_BETA_MONTHS = 24
MIN_BETA_STOCKS = 100
VAR_WINDOW = 60
MIN_VAR_RETURNS = 20
N_DECILES = 10
SPREAD_SCALE = 0.5


def _june_betas(prices: pd.DataFrame, stocks: pd.Index, year: int) -> pd.Series:
    """Betas on SPY from monthly returns ending in June of ``year``."""
    history = prices.loc[prices.index < pd.Timestamp(year=year, month=7, day=1)]
    monthly = history.groupby(history.index.to_period("M")).last()
    returns = (monthly / monthly.shift(1) - 1.0).iloc[-BETA_MONTHS:]
    stock = returns[stocks]
    market = returns[MARKET].to_numpy()
    x = pd.DataFrame(
        np.repeat(market[:, None], len(stocks), axis=1), index=returns.index, columns=stocks
    ).where(stock.notna())
    y = stock.where(x.notna())
    dx = x - x.mean()
    dy = y - y.mean()
    sxx = (dx ** 2).sum()
    valid = (y.count() >= MIN_BETA_MONTHS) & (sxx > 0.0)
    return ((dx * dy).sum()[valid] / sxx[valid]).dropna()


def _variances(prices: pd.DataFrame, stocks: pd.Index) -> pd.Series:
    """Variance of daily returns over the latest ``VAR_WINDOW`` sessions."""
    recent = prices[stocks].iloc[-(VAR_WINDOW + 1):]
    daily = (recent / recent.shift(1) - 1.0).iloc[1:]
    return daily.var(ddof=1)[daily.count() >= MIN_VAR_RETURNS].dropna()


def _spread(signal: pd.Series, cap: pd.Series, stocks: pd.Index) -> pd.Series:
    """Value-weighted lowest decile of ``signal`` minus value-weighted highest decile."""
    ranked = signal.sort_index().sort_values(kind="stable")
    decile = np.arange(len(ranked)) * N_DECILES // len(ranked)
    low = ranked.index[decile == 0]
    high = ranked.index[decile == N_DECILES - 1]
    weights = pd.Series(0.0, index=stocks)
    weights.loc[low] = cap.loc[low] / cap.loc[low].sum()
    weights.loc[high] = -cap.loc[high] / cap.loc[high].sum()
    return weights


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS", "SPY"]
    rebalance = "M"
    lookback = VAR_WINDOW + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = prices.columns.drop(MARKET)
        cap = ctx.accounts.market_cap.reindex(stocks)
        eligible = stocks[(prices[stocks].iloc[-1].notna() & np.isfinite(cap) & (cap > 0.0)).to_numpy()]

        june_done = ctx.date.month > 6 or (ctx.date.month == 6 and ctx.is_month_end)
        june_year = ctx.date.year if june_done else ctx.date.year - 1
        betas = _june_betas(prices, eligible, june_year)
        if len(betas) < MIN_BETA_STOCKS:
            return {}

        variances = _variances(prices, eligible)
        if len(variances) < N_DECILES:
            return {}

        target = SPREAD_SCALE * (_spread(variances, cap, stocks) - _spread(betas, cap, stocks))
        return {ticker: float(weight) for ticker, weight in target.items() if weight != 0.0}
