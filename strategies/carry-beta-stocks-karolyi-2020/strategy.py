"""Currency carry beta long-short in US stocks.

Paper: Karolyi, G. A. and Wu, Y. (2020), "Is Currency Risk Priced in Global
Equity Markets?", Review of Finance. doi:10.1093/rof/rfaa026

Rules (meta.json "rules"):
1. Decide at the last session of each month, using adjusted daily closes and
   simple daily returns.
2. Dollar factor on each day: the equal-weighted average return of FXE, FXY, FXB,
   FXF, FXA and FXC (positive when foreign currencies gain against the US dollar).
3. Carry factor on each day: the average return of FXA and FXC minus the average
   return of FXY and FXF.
4. Take the last 500 daily returns up to and including the decision date (all
   available ones if there are fewer, but never fewer than 250).
5. Eligible stocks are the S&P 500 members on the decision date that have a price
   on that date and at least 250 valid daily returns in the window.
6. For each eligible stock, run an ordinary least squares regression with an
   intercept of its daily return on the SPY return, the dollar factor and the
   carry factor, using only the days on which the stock and all factors have a
   return. The stock's carry beta is the coefficient on the carry factor.
7. Sort eligible stocks by carry beta. Let n be one fifth of the number of
   eligible stocks, rounded down.
8. Buy the n stocks with the highest carry beta, equal-weighted, with total
   weight +50% of NAV.
9. Short the n stocks with the lowest carry beta, equal-weighted, with total
   weight -50% of NAV.
10. All other stocks, SPY and the currency ETFs have zero weight. Hold the
    positions until the next month-end. If fewer than 100 stocks are eligible or
    the factor history is too short, hold nothing.

Implementation notes
* lookback = 501 closes give the 500 daily returns. Returns are computed without
  forward-filling missing prices.
* A day counts for the factors only if SPY and all six currency ETFs have a
  return. "Factor history too short" means fewer than 250 such days.
* The 250-return eligibility test counts the stock's own valid returns in the
  window; the regression then uses the days shared with the factors.
* Stocks with no missing days share one design matrix and are solved together;
  the others are solved one by one on their own days.
* Ties in carry beta are ordered by ticker (stable sort of alphabetical names).
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied there with the data up to that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
CURRENCIES = ["FXE", "FXY", "FXB", "FXF", "FXA", "FXC"]
CARRY_LONG = ["FXA", "FXC"]
CARRY_SHORT = ["FXY", "FXF"]
MAX_RETURNS = 500
MIN_RETURNS = 250
MIN_STOCKS = 100
QUANTILES = 5
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "FXE", "FXY", "FXB", "FXF", "FXA", "FXC"]
    rebalance = "M"
    lookback = MAX_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = (prices / prices.shift(1) - 1.0).iloc[1:].iloc[-MAX_RETURNS:]

        factor_inputs = returns[[MARKET, *CURRENCIES]]
        days = factor_inputs.notna().all(axis=1).to_numpy()
        if int(days.sum()) < MIN_RETURNS:
            return {}

        non_stocks = {MARKET, *CURRENCIES}
        stocks = sorted(t for t in prices.columns if t not in non_stocks)
        priced = prices[stocks].iloc[-1].notna()
        counts = returns[stocks].notna().sum()
        eligible = [t for t in stocks if priced[t] and counts[t] >= MIN_RETURNS]
        if len(eligible) < MIN_STOCKS:
            return {}

        factors = factor_inputs.loc[days]
        market = factors[MARKET]
        dollar = factors[CURRENCIES].mean(axis=1)
        carry = factors[CARRY_LONG].mean(axis=1) - factors[CARRY_SHORT].mean(axis=1)
        design = np.column_stack(
            [
                np.ones(len(factors)),
                market.to_numpy(dtype=float),
                dollar.to_numpy(dtype=float),
                carry.to_numpy(dtype=float),
            ]
        )

        stock_returns = returns.loc[days, eligible].to_numpy(dtype=float)
        observed = ~np.isnan(stock_returns)
        complete = observed.all(axis=0)
        betas = np.empty(len(eligible))
        if complete.any():
            coefs = np.linalg.lstsq(design, stock_returns[:, complete], rcond=None)[0]
            betas[complete] = coefs[3]
        for j in np.flatnonzero(~complete):
            mask = observed[:, j]
            coefs = np.linalg.lstsq(design[mask], stock_returns[mask, j], rcond=None)[0]
            betas[j] = coefs[3]

        ranked = pd.Series(betas, index=eligible).sort_values(kind="stable")
        n = len(ranked) // QUANTILES
        weight = SIDE_WEIGHT / n
        targets = {t: float(weight) for t in ranked.index[-n:]}
        targets.update({t: float(-weight) for t in ranked.index[:n]})
        return targets
