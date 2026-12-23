"""Conditional-beta-neutral momentum on S&P 500 stocks.

Paper: Hollstein, F., Prokopczuk, M. and Wese Simen, C. (2020), "The Conditional
Capital Asset Pricing Model Revisited: Evidence from High-Frequency Betas",
Management Science. doi:10.1287/mnsc.2019.3317

Rules (meta.json "rules"):
1. Decision at the last session of each month. Universe: the S&P 500 members on
   that date that have at least 253 sessions of adjusted closes. SPY is used only
   as the hedge and is not ranked.
2. Momentum signal: the return from the close 252 sessions ago to the close 21
   sessions ago (12-1 momentum, skipping the latest month).
3. Rank stocks by the signal. Long the top decile and short the bottom decile,
   each equal-weighted. Long leg total weight = +0.5 and short leg total
   weight = -0.5.
4. Conditional beta: for every selected stock, estimate beta as
   cov(stock daily return, SPY daily return) / var(SPY daily return) over the
   last 63 sessions. Shrink it as 0.5*beta + 0.5*1.0.
5. Let BL be the average beta of the long leg and BS the average beta of the
   short leg. Net portfolio beta = 0.5*BL - 0.5*BS.
6. SPY hedge weight = -(net portfolio beta), clipped to the range [-0.5, +0.5].
   This makes the portfolio market-neutral, and a negative net beta gives a long
   SPY position.
7. Total absolute weight stays at or below 1.5 plus the hedge, well under the
   limit of 2. Weights are held until the next month-end. Any gap between the
   stock positions and zero is held as cash, which earns nothing.
8. If fewer than 50 stocks are eligible, hold no position.

Implementation notes
* Eligible = stocks whose last 253 closes are all present (no NaN) and positive.
  "Close 252 sessions ago" is row -253 and "close 21 sessions ago" is row -22.
* Decile size = floor(N / 10) stocks per leg (at least 5 since N >= 50). Ties in
  the signal are broken by ticker (alphabetical) for determinism.
* Betas use daily simple returns over the last 63 sessions (64 closes), with the
  same degrees-of-freedom in covariance and variance. If SPY's variance is zero
  or undefined the hedge is set to 0.
* The gross is at most 0.5 + 0.5 + 0.5 = 1.5, so the hedge never needs scaling;
  a guard against exceeding 2 is kept anyway, as the extraction notes ask.
* The engine's forced first decision is not a month-end; it is treated like one.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
MOM_ROWS = 253          # closes needed for the 252-session return
SKIP = 21               # skip the latest month
BETA_WINDOW = 63        # daily returns for beta
SHRINK = 0.5
LEG_WEIGHT = 0.5
HEDGE_CAP = 0.5
MIN_STOCKS = 50
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_ROWS or HEDGE not in prices.columns:
            return {}
        stocks = [c for c in prices.columns if c != HEDGE]
        window = prices[stocks].iloc[-MOM_ROWS:]
        ok = window.notna().all() & (window > 0).all()
        window = window.loc[:, ok]
        signal = window.iloc[-(SKIP + 1)] / window.iloc[0] - 1.0
        signal = signal[signal.map(math.isfinite)]
        if len(signal) < MIN_STOCKS:
            return {}

        n = len(signal) // 10
        ranked = pd.DataFrame({"sig": signal.astype(float), "tkr": signal.index})
        longs = list(ranked.sort_values(["sig", "tkr"], ascending=[False, True])["tkr"].iloc[:n])
        shorts = list(ranked.sort_values(["sig", "tkr"], ascending=[True, True])["tkr"].iloc[:n])

        selected = longs + shorts
        rets = prices[selected + [HEDGE]].iloc[-(BETA_WINDOW + 1):].pct_change().iloc[1:]
        mkt = rets[HEDGE]
        mkt_dev = mkt - mkt.mean()
        var = float((mkt_dev ** 2).sum())
        hedge = 0.0
        if math.isfinite(var) and var > 0.0:
            stk = rets[selected]
            cov = stk.sub(stk.mean()).mul(mkt_dev, axis=0).sum()
            beta = SHRINK * (cov / var) + (1.0 - SHRINK) * 1.0
            bl = float(beta[longs].mean())
            bs = float(beta[shorts].mean())
            net = LEG_WEIGHT * bl - LEG_WEIGHT * bs
            if math.isfinite(net):
                hedge = min(max(-net, -HEDGE_CAP), HEDGE_CAP)

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_WEIGHT / n
        for t in shorts:
            out[t] = -LEG_WEIGHT / n
        stock_gross = 2.0 * LEG_WEIGHT
        if stock_gross + abs(hedge) > MAX_GROSS:
            hedge = math.copysign(max(MAX_GROSS - stock_gross, 0.0), hedge)
        out[HEDGE] = float(hedge)
        return out
