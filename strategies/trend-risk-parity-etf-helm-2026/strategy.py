"""Trend-following risk-parity ETF portfolio (pre-registered "Bet A").

Paper: Helm, C. (2026), "Three Pre-Registered Bets: A One-Shot Out-of-Sample
Test of Retail Strategy Candidates", Figshare. doi:10.6084/m9.figshare.34781529

Rules (meta.json "rules"):
1. Universe: SPY, EFA, EEM, VNQ, GLD, DBC, IEF and TLT. Decisions are made at
   the close of the last session of each month, using adjusted closes in US
   dollars up to and including that day.
2. Inverse-volatility base weights: for each ETF with data, take the sample
   standard deviation of its last 63 daily simple returns. Its base weight is
   1/volatility divided by the sum of 1/volatility over all ETFs with data,
   whether or not they pass the trend filter.
3. Trend filter: an ETF's target is its base weight if its close is above the
   simple average of its last 200 daily closes, including today's; otherwise the
   target is 0. The weight of excluded ETFs is not redistributed and stays in
   cash.
4. Volatility cap: apply the filtered target weights, held constant, to the last
   63 daily returns of the ETFs and annualise the standard deviation of that
   series with the square root of 252. If it exceeds 10%, multiply every weight
   by 10% divided by that volatility. Never scale weights up.
5. Monthly rebalance with a 5-percentage-point no-trade band, applied to each
   ETF: if both its current weight and its new target are non-zero and they
   differ by 0.05 or less, keep the current weight. Entries from zero and exits
   to zero are always carried out.
6. No leverage: apply reductions and exits first. Then apply increases and
   entries in alphabetical ticker order, limiting each increase to the free cash
   left (1 minus the sum of weights at that moment). Skip an increase if free
   cash is 0.000001 or less. The remaining cash earns nothing.
7. Current weights: rebuild them by replaying the rules above over the previous
   12 month-ends, starting from all cash. Between consecutive month-ends each
   held weight drifts as w_i * (1 + r_i) / (1 + sum_j w_j * r_j), where r is the
   ETF's return over that month. Drift the last result to the current month-end
   before applying the band.

Implementation notes
* "With data" means at least 200 closes up to the month-end in question.
* Standard deviations use ddof=1.
* Month-ends are the last close of each calendar month in the window. The
  decision date is always the latest one (on the engine's forced initial
  decision, which is not a month-end, the latest close stands in for it).
* Current weights come from the replay (rule 7), not from ctx.holdings. The
  full resulting weight vector is returned, so an ETF kept by the band is sent
  at its replayed, drifted weight.
* Weight changes smaller than 1e-9 are skipped, and weights below 1e-9 count as
  zero.
* lookback = 480 sessions: 12 previous month-ends plus 200 closes before the
  earliest of them.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_DAYS = 63
SMA_DAYS = 200
ANNUAL_DAYS = 252
VOL_CAP = 0.10
BAND = 0.05
MIN_CASH = 0.000001
TOL = 1e-9
REPLAY_MONTHS = 12


def _targets(closes: pd.DataFrame) -> dict[str, float]:
    """Rules 2-4, using only the rows of ``closes`` (the last one is the month-end)."""
    target = pd.Series(0.0, index=closes.columns)
    returns = closes.iloc[-(VOL_DAYS + 1):].pct_change().iloc[1:]
    vol = returns.std(ddof=1) * math.sqrt(ANNUAL_DAYS)
    valid = (closes.count() >= SMA_DAYS) & (vol > 0.0)
    if not valid.any():
        return target.to_dict()

    inverse = 1.0 / vol[valid]
    base = inverse / inverse.sum()
    close = closes.iloc[-1]
    sma = closes.iloc[-SMA_DAYS:].mean()
    above = close[base.index] > sma[base.index]
    target.loc[base.index] = base.where(above, 0.0)

    portfolio = returns.mul(target, axis=1).sum(axis=1)
    portfolio_vol = float(portfolio.std(ddof=1)) * math.sqrt(ANNUAL_DAYS)
    if portfolio_vol > VOL_CAP:
        target = target * (VOL_CAP / portfolio_vol)
    return target.to_dict()


def _trade(current: dict[str, float], target: dict[str, float]) -> dict[str, float]:
    """Rules 5-6: no-trade band, then reductions first and increases from free cash."""
    new = dict(current)
    increases = []
    for ticker in sorted(current):
        have = current[ticker]
        want = target[ticker]
        change = abs(want - have)
        if change < TOL:
            continue
        if abs(have) >= TOL and abs(want) >= TOL and change <= BAND:
            continue
        if want < have:
            new[ticker] = want
        else:
            increases.append(ticker)

    for ticker in increases:
        free = 1.0 - sum(new.values())
        if free <= MIN_CASH:
            continue
        new[ticker] += min(target[ticker] - new[ticker], free)
    return new


def _drift(weights: dict[str, float], returns: pd.Series) -> dict[str, float]:
    """Rule 7: let the held weights drift with one month's returns."""
    growth = 1.0 + sum(w * float(returns[t]) for t, w in weights.items())
    return {t: w * (1.0 + float(returns[t])) / growth for t, w in weights.items()}


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "VNQ", "GLD", "DBC", "IEF", "TLT"]
    rebalance = "M"
    lookback = 480

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        last_of_month = np.flatnonzero(months[:-1] != months[1:])
        month_ends = np.append(last_of_month, len(prices) - 1)[-(REPLAY_MONTHS + 1):]

        current = {t: 0.0 for t in self.universe}
        previous = None
        for position in month_ends:
            if previous is not None:
                returns = (prices.iloc[position] / prices.iloc[previous] - 1.0).fillna(0.0)
                current = _drift(current, returns)
            current = _trade(current, _targets(prices.iloc[: position + 1]))
            previous = position

        return {t: (float(current[t]) if current[t] >= TOL else 0.0) for t in self.universe}
