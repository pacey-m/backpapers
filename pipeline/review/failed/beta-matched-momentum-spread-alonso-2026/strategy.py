"""Low-variance spread minus low-beta spread.

Paper: Noguer Alonso, M. (2026), "Low Risk, Momentum and the Choice of
Benchmark", Zenodo. doi:10.5281/zenodo.25396173

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date.
   Sort them twice, independently: once on variance and once on beta. SPY is
   only the market series for beta and always has weight 0.
2. Variance sort, updated every month: for each member compute the sample
   variance of its daily simple returns over the last 60 sessions up to and
   including the decision date. A stock needs at least 20 valid daily returns.
3. Beta sort, based on June rankings: take the most recent June month-end up to
   and including the decision date. For each current member, regress its monthly
   simple returns (month-end close to month-end close) on SPY's monthly returns,
   with an intercept. Use up to 60 monthly returns ending at that June
   month-end, as many as the price history holds, and require at least 16 (our
   choice, forced by the data; the paper requires 24). The slope is the stock's
   beta, held unchanged until the next June month-end.
4. In each sort, rank the eligible members and form the bottom and top deciles,
   each with floor(N/10) stocks, where N is the number of eligible stocks in
   that sort. Stocks are equally weighted within a decile (our choice; the paper
   value-weights). Each spread is long the bottom (lowest-risk) decile and short
   the top (highest-risk) decile.
5. Hold the variance spread minus the beta spread, at half scale. The
   low-variance decile gets a total weight of +0.5, the high-variance decile
   -0.5, the low-beta decile -0.5 and the high-beta decile +0.5. Add the weights
   of a stock that appears in several deciles. No beta neutralisation,
   volatility scaling or other filter is applied. If either sort has fewer than
   10 eligible stocks, hold nothing.

Implementation notes
* Beta is recomputed on every call from history cut at the latest June
  month-end, for the members on the decision date. No state is kept.
* A month-end close is the close on the last session of the month in the window.
  A monthly return needs both month-end closes (no forward fill), and the
  regression uses the months where both the stock and SPY have a return.
* Stocks without a price on the decision date are not eligible.
* Ranking ties are broken by ticker name.
* lookback = 700 sessions, as assumed in meta.json. The June beta stays in use
  for up to 11 months, so a window of about 500 sessions would leave too few
  monthly returns in the later months. The engine contract says index prices
  start in 2016 and allow a lookback of about 500 at the start of 2018, so
  early windows cannot hold the full 700 sessions; data_coverage should be
  checked for this.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
VAR_WINDOW = 60
MIN_DAILY = 20
BETA_MONTHS = 60
MIN_MONTHS = 16
RANK_MONTH = 6
DECILES = 10
LEG = 0.5


def _variances(prices: pd.DataFrame, stocks: list[str]) -> pd.Series:
    """Sample variance of the last VAR_WINDOW daily returns, eligible stocks only."""
    closes = prices[stocks].iloc[-(VAR_WINDOW + 1):]
    daily = (closes / closes.shift(1) - 1.0).iloc[1:]
    return daily.var(ddof=1)[daily.count() >= MIN_DAILY].dropna()


def _june_betas(prices: pd.DataFrame, stocks: list[str], ctx: Context) -> pd.Series:
    """Monthly-return betas on MARKET as of the latest June month-end."""
    date = ctx.date
    june_passed = date.month > RANK_MONTH or (date.month == RANK_MONTH and ctx.is_month_end)
    year = date.year if june_passed else date.year - 1

    months = prices.index.to_period("M")
    cutoff = pd.Period(year=year, month=RANK_MONTH, freq="M")
    month_end_rows = (months <= cutoff) & ~months.duplicated(keep="last")
    monthly = prices.loc[month_end_rows, [MARKET, *stocks]]
    returns = (monthly / monthly.shift(1) - 1.0).iloc[1:].iloc[-BETA_MONTHS:]

    y = returns[stocks].to_numpy(dtype=float)
    x = returns[MARKET].to_numpy(dtype=float)[:, None]
    valid = np.isfinite(y) & np.isfinite(x)
    n = valid.sum(axis=0)
    count = np.maximum(n, 1)
    x_valid = np.where(valid, x, 0.0)
    y_valid = np.where(valid, y, 0.0)
    dx = np.where(valid, x_valid - x_valid.sum(axis=0) / count, 0.0)
    dy = np.where(valid, y_valid - y_valid.sum(axis=0) / count, 0.0)
    sxx = (dx ** 2).sum(axis=0)
    sxy = (dx * dy).sum(axis=0)

    eligible = (n >= MIN_MONTHS) & (sxx > 0.0)
    return pd.Series(sxy[eligible] / sxx[eligible], index=pd.Index(stocks)[eligible], dtype=float)


def _deciles(measure: pd.Series) -> tuple[list[str], list[str]]:
    """Bottom (lowest) and top (highest) deciles; ties are ordered by ticker."""
    ranked = measure.sort_index().sort_values(kind="stable")
    size = len(ranked) // DECILES
    return list(ranked.index[:size]), list(ranked.index[-size:])


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        stocks = sorted(t for t in prices.columns if t != MARKET and pd.notna(last[t]))
        if len(stocks) < DECILES:
            return {}

        variance = _variances(prices, stocks)
        beta = _june_betas(prices, stocks, ctx)
        if len(variance) < DECILES or len(beta) < DECILES:
            return {}

        low_var, high_var = _deciles(variance)
        low_beta, high_beta = _deciles(beta)

        target: dict[str, float] = {}
        for members, total in (
            (low_var, LEG),
            (high_var, -LEG),
            (low_beta, -LEG),
            (high_beta, LEG),
        ):
            for ticker in members:
                target[ticker] = target.get(ticker, 0.0) + total / len(members)
        return target
