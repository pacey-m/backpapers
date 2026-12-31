"""Multi-asset trend with volatility scaling.

Paper: Mthembu, S. (2026), "Six Remixed Anomalies, One Frozen Test:
Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the
Month Does Not", Zenodo. doi:10.5281/zenodo.24629009

Rules (meta.json "rules"):
1. Trade eight ETFs, each with a base slice of 1/8: SPY, EFA, EEM, IEF, TLT,
   GLD, DBC and VNQ (the choice of tickers is ours). BIL is used only to measure
   the return on cash, and its weight is always 0.
2. Decide at the last session of each month (our choice of monthly frequency),
   using adjusted closes up to and including that date; the trade executes at
   the next session's close.
3. For each ETF, compute its 6-month return: this month-end close divided by the
   month-end close six months earlier, minus 1. Compute BIL's return over the
   same dates. The ETF is 'on' only if its return is strictly greater than
   BIL's; otherwise its weight is 0. There are no short positions.
4. For each ETF that is on, set its weight to (1/8) x (10% / sigma). Sigma is the
   standard deviation of its last 63 daily returns times the square root of 252.
   Scaling is applied asset by asset, with no cap on the individual multiplier
   (the 63-session window, the per-asset scaling and the absence of a cap are our
   choices).
5. No no-trade band: every month, reset all positions to the target weights. The
   slices of ETFs that are off are not redistributed, and uninvested capital
   stays in cash. If the weights sum to more than 2, scale them all down
   proportionally so that they sum to 2 (engine limit, our choice).

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest one, and the reference is six month-ends
  before it (7 observations). On the engine's forced first decision, which is not
  a month-end, the latest close stands in for the current month-end close.
* Sigma uses simple daily returns and the sample standard deviation (ddof=1).
* An ETF without enough history, or with a zero or undefined sigma, gets weight
  0. If BIL's return is unavailable, every ETF gets weight 0.
* lookback = 160 sessions always reaches the month-end six months back.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["SPY", "EFA", "EEM", "IEF", "TLT", "GLD", "DBC", "VNQ"]
CASH = "BIL"
SLICE = 1.0 / 8.0
TARGET_VOL = 0.10
MOMENTUM_MONTHS = 6
VOL_WINDOW = 63
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "IEF", "TLT", "GLD", "DBC", "VNQ", "BIL"]
    rebalance = "M"
    lookback = 160

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MOMENTUM_MONTHS + 1:
            return target

        momentum = month_end.iloc[-1] / month_end.iloc[-1 - MOMENTUM_MONTHS] - 1.0
        cash_return = float(momentum[CASH])
        if not math.isfinite(cash_return):
            return target

        for ticker in ASSETS:
            asset_return = float(momentum[ticker])
            if not math.isfinite(asset_return) or asset_return <= cash_return:
                continue
            daily = prices[ticker].pct_change().iloc[-VOL_WINDOW:]
            if daily.count() < VOL_WINDOW:
                continue
            sigma = float(daily.std(ddof=1)) * math.sqrt(252.0)
            if not math.isfinite(sigma) or sigma <= 0.0:
                continue
            target[ticker] = SLICE * TARGET_VOL / sigma

        gross = sum(target.values())
        if gross > MAX_GROSS:
            target = {ticker: w * MAX_GROSS / gross for ticker, w in target.items()}
        return target
