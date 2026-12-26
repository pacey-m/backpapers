"""Downside beta premium: long high downside beta, short low downside beta.

Paper: Rashid, A. and Hamid, F. (2015), "Downside risk analysis of returns on the
Karachi Stock Exchange", Managerial Finance. doi:10.1108/mf-09-2014-0245

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted daily closes of the
   S&P 500 members on that date and of SPY.
2. Estimation window: the last 252 daily simple returns up to and including the
   decision date (253 closes).
3. Eligible stocks are current members with a valid close on all 253 sessions.
4. Let m be SPY's daily return and mu_m its mean over the window. Let r_i be
   stock i's daily return and mu_i its mean over the window.
5. Downside beta (Harlow-Rao form) of stock i = sum over all 252 days of
   (r_i - mu_i) * min(m - mu_m, 0), divided by the sum over all 252 days of
   min(m - mu_m, 0) squared.
6. Rank the eligible stocks by downside beta. The top fifth (highest, count =
   floor(N/5)) is the long leg and the bottom fifth (lowest, same count) is the
   short leg.
7. Long leg: equal weights summing to +50% of NAV. Short leg: equal weights
   summing to -50% of NAV. All other stocks and SPY have zero weight.
8. Hold until the next month-end, then recompute and rebalance to the new target
   weights. If fewer than 50 stocks are eligible, hold nothing.

Implementation notes
* SPY is signal-only: it is left out of the ranking and never given a weight.
* A valid close is a finite, positive price. Missing prices are not filled.
* Ties in downside beta are broken by ticker (ascending sort on (beta, ticker)).
* Nothing is held if the window is short, SPY lacks a valid close in it, or SPY
  has no below-mean day (downside beta is then undefined).
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied there using the data up to that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
RETURN_DAYS = 252
CLOSES = RETURN_DAYS + 1
QUANTILES = 5
MIN_ELIGIBLE = 50
LEG_GROSS = 0.50


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < CLOSES or MARKET not in prices.columns:
            return {}
        window = prices.iloc[-CLOSES:]

        market = window[MARKET].to_numpy(dtype=float)
        if not (np.isfinite(market) & (market > 0.0)).all():
            return {}

        stocks = window.drop(columns=MARKET)
        values = stocks.to_numpy(dtype=float)
        valid = (np.isfinite(values) & (values > 0.0)).all(axis=0)
        tickers = stocks.columns[valid]
        if len(tickers) < MIN_ELIGIBLE:
            return {}
        closes = values[:, valid]

        market_returns = market[1:] / market[:-1] - 1.0
        stock_returns = closes[1:] / closes[:-1] - 1.0

        downside = np.minimum(market_returns - market_returns.mean(), 0.0)
        denominator = float((downside ** 2).sum())
        if denominator <= 0.0:
            return {}
        demeaned = stock_returns - stock_returns.mean(axis=0)
        betas = (demeaned * downside[:, None]).sum(axis=0) / denominator

        ranked = sorted((float(beta), str(ticker)) for beta, ticker in zip(betas, tickers))
        count = len(ranked) // QUANTILES
        short_leg = ranked[:count]
        long_leg = ranked[-count:]
        size = LEG_GROSS / count

        target = {ticker: size for _, ticker in long_leg}
        target.update({ticker: -size for _, ticker in short_leg})
        return target
