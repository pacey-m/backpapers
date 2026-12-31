"""Betting against beta among high-coskewness stocks.

Paper: Schneider, P. G., Wagner, C. and Zechner, J. (2020), "Low-Risk
Anomalies?", The Journal of Finance. doi:10.1111/jofi.12910

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date that
   have a price that day and enough history for both measures below. SPY is the
   market and is never ranked or held.
2. Coskewness, using daily simple returns over the last 252 sessions (at least
   120 valid observations, our choice): regress the stock's return on SPY's
   return with an intercept and take the residuals e. Let m be SPY's return
   minus its mean over the same observations. Coskewness =
   mean(e * m^2) / (sqrt(mean(e^2)) * mean(m^2)). This is the Harvey-Siddique
   direct coskewness; no risk-free rate is subtracted (our choice).
3. Volatilities for beta: the standard deviations of the stock's and SPY's
   one-day log returns over the last 252 sessions (at least 120 valid
   observations for the stock).
4. Correlation for beta: the correlation between the stock's and SPY's
   overlapping three-day log returns (sum of the last three daily log returns,
   computed every session) over all the history available up to 1260 sessions,
   with at least 400 valid three-day observations (our choice; the paper uses
   five years and requires 750 days).
5. Beta = 0.6 * (correlation * stock volatility / SPY volatility) + 0.4 * 1.
6. Sort the eligible stocks into quintiles on coskewness and, independently,
   into quintiles on beta (both sorts over the same set of stocks). Keep the
   quintile with the highest coskewness values.
7. Within the highest-coskewness quintile, buy the stocks that are in the
   lowest-beta quintile and short those in the highest-beta quintile. Weight
   each side equally, with total long weight +1.0 and total short weight -1.0,
   with no beta scaling. Hold until the next month-end. If either side is empty,
   hold no positions (our choice).

Implementation notes
* lookback = 500 sessions, about the most an index universe can have when the
  backtest starts in 2018 (its prices begin in 2016). The correlation therefore
  uses at most 497 three-day returns, not the 1260-session ceiling in rule 4
  (nor the "about 700" mentioned in the meta.json deviations).
* Prices are not forward-filled. A return exists only if both of its end prices
  exist, and a three-day return only if all three daily returns exist.
* The regression, coskewness and correlation use SPY on the same dates as the
  stock. SPY's volatility uses all of the last 252 sessions.
* Quintiles are formed on percentile rank, with ties broken by ticker order.
* Each side's total is a hair below 1 so that rounding cannot push gross
  exposure above 2.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
DAILY_WINDOW = 252
MIN_DAILY_OBS = 120
CORR_WINDOW = 1260
MIN_CORR_OBS = 400
BETA_SHRINK = 0.6
QUINTILES = 5
SIDE_WEIGHT = 1.0 - 1e-9


def _same_dates(stocks: pd.DataFrame, market: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Stock and market returns, NaN wherever either of the two is missing."""
    valid = stocks.notna().to_numpy() & market.notna().to_numpy()[:, None]
    y = stocks.where(valid)
    x = pd.DataFrame(
        np.where(valid, market.to_numpy()[:, None], np.nan),
        index=stocks.index,
        columns=stocks.columns,
    )
    return y, x


def _coskewness(stocks: pd.DataFrame, market: pd.Series) -> pd.Series:
    """Harvey-Siddique direct coskewness of each column with the market."""
    y, x = _same_dates(stocks, market)
    m = x - x.mean()
    dy = y - y.mean()
    slope = (m * dy).mean() / (m ** 2).mean()
    resid = dy - m * slope
    coskew = (resid * m ** 2).mean() / (np.sqrt((resid ** 2).mean()) * (m ** 2).mean())
    return coskew.where(y.count() >= MIN_DAILY_OBS)


def _correlation(stocks: pd.DataFrame, market: pd.Series) -> pd.Series:
    """Correlation of each column with the market on their common dates."""
    y, x = _same_dates(stocks, market)
    dx = x - x.mean()
    dy = y - y.mean()
    corr = (dx * dy).mean() / np.sqrt((dx ** 2).mean() * (dy ** 2).mean())
    return corr.where(y.count() >= MIN_CORR_OBS)


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = prices.iloc[-1]
        names = [t for t in prices.columns if t != MARKET and pd.notna(today[t])]
        if not names:
            return {}

        gross = prices / prices.shift(1)
        simple = gross - 1.0
        logs = np.log(gross)
        three_day = logs + logs.shift(1) + logs.shift(2)

        daily_simple = simple.iloc[-DAILY_WINDOW:]
        daily_logs = logs.iloc[-DAILY_WINDOW:]
        long_three = three_day.iloc[-CORR_WINDOW:]

        coskew = _coskewness(daily_simple[names], daily_simple[MARKET])

        stock_vol = daily_logs[names].std().where(daily_logs[names].count() >= MIN_DAILY_OBS)
        market_vol = float(daily_logs[MARKET].std())
        if not market_vol > 0.0:
            return {}
        corr = _correlation(long_three[names], long_three[MARKET])
        beta = BETA_SHRINK * (corr * stock_vol / market_vol) + (1.0 - BETA_SHRINK)

        measures = pd.DataFrame({"coskew": coskew, "beta": beta})
        eligible = measures.replace([np.inf, -np.inf], np.nan).dropna().sort_index()
        count = len(eligible)
        if count == 0:
            return {}

        coskew_rank = eligible["coskew"].rank(method="first")
        beta_rank = eligible["beta"].rank(method="first")
        high_coskew = coskew_rank * QUINTILES > (QUINTILES - 1) * count
        low_beta = beta_rank * QUINTILES <= count
        high_beta = beta_rank * QUINTILES > (QUINTILES - 1) * count

        longs = eligible.index[high_coskew & low_beta]
        shorts = eligible.index[high_coskew & high_beta]
        if len(longs) == 0 or len(shorts) == 0:
            return {}

        target = {t: SIDE_WEIGHT / len(longs) for t in longs}
        target.update({t: -SIDE_WEIGHT / len(shorts) for t in shorts})
        return target
