"""Beta-sorted long-short (betting against beta) on the S&P 500.

Paper: Cederburg, S. and O'Doherty, M. S. (2016), "Does It Pay to Bet Against
Beta? On the Conditional Performance of the Beta Anomaly", Journal of Finance
71(2), 737-774. doi:10.1111/jofi.12383

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. SPY is used only as the
   market proxy and always has weight 0.
2. At each month-end session, compute each stock's beta as the OLS slope of its
   daily returns on SPY daily returns over the last 252 sessions. Require at
   least 200 valid return observations; otherwise exclude the stock.
3. Shrink each beta toward 1 (Vasicek-style): beta_adj = 0.6*beta + 0.4*1.
4. Rank stocks by beta_adj. The long leg is the lowest-beta quintile and the
   short leg is the highest-beta quintile.
5. Within each leg, weight stocks equally. Let bL and bS be the average beta_adj
   of the long and short legs.
6. Set the long leg total weight to +0.5/bL and the short leg total weight to
   -0.5/bS. Each leg then has a beta contribution of 0.5, so the net beta is
   about 0. Gross exposure is typically about 1.2.
7. If gross exposure exceeds 2, scale both legs down proportionally. Any capital
   not invested stays in cash, which earns nothing.
8. Hold until the next month-end, then recompute and rebalance fully.

Implementation notes
* Daily returns are close-to-close changes of adjusted closes. The window is the
  last 252 returns (253 price rows). A return observation is valid when both the
  stock's and SPY's returns are finite; the OLS slope uses only the valid days
  of each stock (rule 2's "at least 200 valid observations" governs, rather than
  dropping every stock with any missing data).
* Quintile size is floor(N / 5) of the N stocks with a valid beta. Ranking ties
  are broken by ticker. If there are fewer than 5 valid stocks, or a leg's
  average beta_adj is not positive (rule 6 is undefined then), hold nothing.
* The extraction step's "fewer than 50 valid stocks -> no positions" guard is
  not in the rules and is not applied (with ~500 members it would not bind).
* The engine's forced first decision is not a month-end; it is treated like one.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 252
MIN_OBS = 200
SHRINK = 0.6
QUANTILES = 5
LEG_BETA = 0.5
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = [c for c in prices.columns if c != MARKET]
        rets = (prices / prices.shift(1) - 1.0).iloc[-WINDOW:]

        R = rets[stocks].to_numpy(dtype=float)
        m = rets[MARKET].to_numpy(dtype=float)[:, None]
        valid = np.isfinite(R) & np.isfinite(m)
        n = valid.sum(axis=0)

        with np.errstate(divide="ignore", invalid="ignore"):
            mean_r = np.where(valid, R, 0.0).sum(axis=0) / n
            mean_m = np.where(valid, m, 0.0).sum(axis=0) / n
            dr = R - mean_r
            dm = m - mean_m
            cov = np.where(valid, dr * dm, 0.0).sum(axis=0)
            var = np.where(valid, dm * dm, 0.0).sum(axis=0)
            beta = cov / var

        ok = (n >= MIN_OBS) & (var > 0.0) & np.isfinite(beta)
        beta_adj = pd.Series(SHRINK * beta + (1.0 - SHRINK), index=stocks)[ok]

        out: dict[str, float] = {MARKET: 0.0}
        q = len(beta_adj) // QUANTILES
        if q == 0:
            return out

        ranked = beta_adj.sort_index().sort_values(kind="mergesort")
        long_leg = ranked.iloc[:q]
        short_leg = ranked.iloc[-q:]
        b_long = float(long_leg.mean())
        b_short = float(short_leg.mean())
        if b_long <= 0.0 or b_short <= 0.0:
            return out

        long_total = LEG_BETA / b_long
        short_total = LEG_BETA / b_short
        gross = long_total + short_total
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0

        w_long = float(long_total * scale / q)
        w_short = float(-short_total * scale / q)
        for t in long_leg.index:
            out[str(t)] = w_long
        for t in short_leg.index:
            out[str(t)] = w_short
        return out
