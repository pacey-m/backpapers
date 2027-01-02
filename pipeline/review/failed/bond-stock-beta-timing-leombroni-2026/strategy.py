"""Treasury timing with the bond-stock beta.

Paper: Leombroni, M., Pflueger, C. E. and Sunderam, A. (2026), "Risk and Return
in Government Bonds", NBER Working Paper 35973. doi:10.2139/ssrn.7697798
The paper measures the link between bond-stock betas and bond excess returns but
tests no trade on it: the trading rule is ours.

Rules (meta.json "rules"):
1. Trade three Treasury maturities separately: ZT=F, ZF=F and ZN=F stand in for
   the paper's 3-, 6- and 11-year bonds (our choice of contracts). ES=F is the
   stock market and is used only as a signal; its weight is always 0.
2. At the last session of each month, compute monthly returns for each of the
   four futures from month-end prices (month-end price divided by the previous
   month-end price, minus 1). Futures returns are already excess returns, so no
   risk-free rate is subtracted.
3. For each Treasury future, estimate its beta as the slope of an ordinary least
   squares regression, with intercept, of its monthly returns on the monthly
   ES=F returns over the latest 60 months, including the month that just ended.
4. Turn each beta into a signal: +1 (long) if the beta is above zero, -1 (short)
   if it is below zero, and 0 if it is exactly zero (trading the sign, with zero
   as the cut-off, is our choice).
5. Hold each monthly signal for 12 months through overlapping portfolios: each
   maturity's position is the simple average of its signals at the last 12
   month-ends, including the current one (our choice of implementation). While
   fewer than 12 signals exist, average those that do.
6. Each maturity gets one third of NAV in notional terms: its target weight is
   one third times its average signal (equal weights are our choice). Gross
   exposure is therefore at most 1. No volatility scaling, filter or stop;
   rebalance to these weights every month.

Implementation notes
* A month-end price is the last close of each calendar month. If the decision
  date is not a month-end (the engine's forced first decision), the unfinished
  month is left out, so every signal is formed at a true month-end.
* All history is used (expanding = True). The 12 signals are recomputed on every
  call, each from its own trailing 60 monthly returns. lookback = 1300 sessions
  is what the first decision needs for at least one beta.
* A signal exists only if all 60 returns of both futures are available. A
  maturity with no signal gets weight 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BONDS = ("ZT=F", "ZF=F", "ZN=F")
STOCK = "ES=F"
BETA_MONTHS = 60
HOLD_MONTHS = 12
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["ZT=F", "ZF=F", "ZN=F", "ES=F"]
    rebalance = "M"
    lookback = 1300
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]
        returns = (month_end / month_end.shift(1) - 1.0).iloc[1:]
        stock = returns[STOCK].to_numpy(dtype=float)

        target = {STOCK: 0.0}
        for ticker in BONDS:
            bond = returns[ticker].to_numpy(dtype=float)
            signals: list[float] = []
            for lag in range(HOLD_MONTHS):
                end = len(returns) - lag
                if end < BETA_MONTHS:
                    break
                x = stock[end - BETA_MONTHS:end]
                y = bond[end - BETA_MONTHS:end]
                if not (np.isfinite(x).all() and np.isfinite(y).all()):
                    continue
                dx = x - x.mean()
                variance = float(dx @ dx)
                if variance <= 0.0:
                    continue
                beta = float(dx @ (y - y.mean())) / variance
                signals.append(float(np.sign(beta)))
            target[ticker] = SLICE * sum(signals) / len(signals) if signals else 0.0
        return target
