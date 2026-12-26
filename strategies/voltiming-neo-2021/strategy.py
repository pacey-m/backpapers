"""Volatility timing with the slope of volatility deciles.

Paper: Neo, P. L. and Tee, C. W. (2021), "Volatility Timing under Low-Volatility
Strategy", The Journal of Portfolio Management. doi:10.3905/jpm.2021.1.293

Rules (meta.json "rules"):
1. Decide at the last session of each month, using only daily adjusted closes up
   to that day. The stocks considered are the S&P 500 members on the decision
   date.
2. Let t be the current month-end and t-1 the previous month-end. For each stock,
   measure volatility at t-1 as the standard deviation of its daily simple
   returns over the 252 sessions ending at t-1. A stock needs all 252 returns and
   a price at t to be included.
3. Rank these stocks by that volatility and split them into ten groups of as
   nearly equal size as possible: decile 1 is the least volatile and decile 10
   the most volatile.
4. For each decile, compute the equal-weighted average of its stocks' simple
   returns from the close at t-1 to the close at t.
5. Run an ordinary least squares regression, with an intercept, of the ten decile
   returns on the decile number (1 to 10). Compute the usual t-statistic of the
   slope (8 degrees of freedom).
6. If the slope is positive and its t-statistic exceeds 2.306 (5% two-sided), the
   target for the next month is the high-volatility portfolio. In every other
   case (insignificant or negative slope) it is the low-volatility portfolio.
7. Re-sort the stocks at t by the standard deviation of their daily returns over
   the 252 sessions ending at t (all 252 returns required), again into ten
   groups.
8. Buy the chosen group at t: decile 10 if the signal says high volatility,
   otherwise decile 1. Weight its stocks equally, with weights summing to 100% of
   NAV. All other stocks get zero weight. There are no short positions and no
   leverage.
9. Hold until the next month-end, when the whole procedure is repeated. The
   portfolio is always invested in stocks. The low-volatility decile is the
   default holding.

Implementation notes
* t is the decision date (the last row of ``prices``) and t-1 is the last session
  of the previous calendar month. The engine's one forced initial decision is not
  a month-end; there the decision date stands in for t.
* Returns are never forward-filled: a missing close makes the returns next to it
  missing, which excludes the stock from that sort.
* The re-sort at t (rule 7) includes every current member with all 252 returns
  ending at t, whether or not it qualified for the sort at t-1.
* Ties in volatility are broken by ticker. When the stocks do not divide evenly,
  ``numpy.array_split`` gives the lower deciles one extra stock.
* The slope test is written as slope > 2.306 * standard error, which also avoids
  dividing by a zero standard error.
* Data guard: if either sort has fewer than 100 eligible stocks, or there are
  fewer than 253 closes up to t-1, no position is held.
* lookback = 300 sessions covers the 253 closes up to t-1 plus the current month.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_RETURNS = 252
DECILES = 10
T_CRITICAL = 2.306
MIN_STOCKS = 100


def volatility(closes: pd.DataFrame) -> pd.Series:
    """Std of daily returns for the stocks that have every return in ``closes``."""
    returns = (closes / closes.shift(1) - 1.0).iloc[1:]
    complete = returns.columns[returns.notna().all()]
    return returns[complete].std()


def split_deciles(vol: pd.Series) -> list[list[str]]:
    """Tickers in ten groups, least volatile first; ties broken by ticker."""
    ranked = vol.sort_index().sort_values(kind="stable")
    return [list(group) for group in np.array_split(ranked.index.to_numpy(), DECILES)]


def slope_is_significantly_positive(decile_returns: np.ndarray) -> bool:
    """OLS of the decile returns on the decile number, with an intercept."""
    x = np.arange(1, DECILES + 1, dtype=float)
    x_dev = x - x.mean()
    y_dev = decile_returns - decile_returns.mean()
    sxx = float((x_dev ** 2).sum())
    slope = float((x_dev * y_dev).sum()) / sxx
    residuals = y_dev - slope * x_dev
    variance = float((residuals ** 2).sum()) / (DECILES - 2)
    std_error = math.sqrt(variance / sxx)
    return slope > 0.0 and slope > T_CRITICAL * std_error


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        # Number of rows up to and including t-1, the previous month-end.
        previous_rows = int((months < months[-1]).sum())
        if previous_rows < VOL_RETURNS + 1:
            return {}

        close_now = prices.iloc[-1]
        close_previous = prices.iloc[previous_rows - 1]

        # Signal: last month's returns of the deciles formed at t-1.
        previous_vol = volatility(prices.iloc[previous_rows - VOL_RETURNS - 1:previous_rows])
        previous_vol = previous_vol[close_now[previous_vol.index].notna()]
        if len(previous_vol) < MIN_STOCKS:
            return {}
        month_return = close_now / close_previous - 1.0
        decile_returns = np.array(
            [float(month_return[group].mean()) for group in split_deciles(previous_vol)]
        )
        high_volatility = slope_is_significantly_positive(decile_returns)

        # Portfolio: re-sort at t and buy the chosen decile.
        current_vol = volatility(prices.iloc[-(VOL_RETURNS + 1):])
        if len(current_vol) < MIN_STOCKS:
            return {}
        deciles = split_deciles(current_vol)
        chosen = deciles[-1] if high_volatility else deciles[0]
        weight = 1.0 / len(chosen)
        return {ticker: weight for ticker in chosen}
