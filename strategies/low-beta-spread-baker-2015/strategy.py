"""Low-beta minus high-beta stock spread (low-risk anomaly), SPY beta-hedged.

Paper: Baker, M. P. and Wurgler, J. A. (2015), "Do Strict Capital Requirements
Raise the Cost of Capital? Bank Regulation, Capital Structure, and the Low-Risk
Anomaly", American Economic Review (Papers & Proceedings).
doi:10.1257/aer.p20151092

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time), plus
   SPY as a hedge.
2. At each month-end, compute each stock's beta as the OLS slope of its daily
   returns on SPY daily returns over the last 252 sessions. Require at least 200
   valid return observations; otherwise exclude the stock.
3. Rank the eligible stocks by beta. The long leg is the lowest 30% by beta and
   the short leg is the highest 30%.
4. Weights: each long stock gets +0.5/N_long and each short stock gets
   -0.5/N_short, so each leg is 50% of NAV.
5. Beta hedge: compute the long leg's average beta bL and the short leg's
   average beta bH. The net portfolio beta is 0.5*(bL - bH), which is typically
   negative. Set SPY weight = 0.5*(bH - bL), clipped to the range [-0.5, 0.5].
   This leaves the portfolio close to market-neutral.
6. Hold until the next month-end rebalance. Total gross exposure is at most
   1.5. The rest is cash earning nothing.

Implementation notes
* Simple daily returns (p_t / p_{t-1} - 1), computed from the window without
  forward-filling; a return is "valid" when both the stock's and SPY's returns
  on that day are finite. Beta is the OLS slope over the valid days only.
* lookback = 253 rows gives exactly the last 252 daily returns.
* SPY is never ranked; it is only the market proxy and the hedge.
* Leg size is floor(0.30 * number of eligible stocks). Ties in beta are broken
  by ticker (alphabetical) for determinism.
* Per the extraction notes: if either leg would hold fewer than 10 names, the
  portfolio goes flat (empty dict); this is the simpler of "no change or flat".
* Stocks with zero return variance are still ranked (beta is defined since only
  SPY's variance is in the denominator); if SPY's variance over a stock's valid
  days is zero, that stock is excluded.
* The engine's forced first decision is not a month-end; the rule is applied
  there to the latest 252 sessions all the same.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
WINDOW = 252
MIN_OBS = 200
LEG_FRACTION = 0.30
LEG_WEIGHT = 0.5
HEDGE_CAP = 0.5
MIN_LEG_NAMES = 10


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = (prices / prices.shift(1) - 1.0).iloc[-WINDOW:]
        x = rets[HEDGE].to_numpy(dtype=float)
        stocks = rets.drop(columns=[HEDGE])
        y = stocks.to_numpy(dtype=float)

        valid = np.isfinite(y) & np.isfinite(x)[:, None]
        n = valid.sum(axis=0)
        n_safe = np.maximum(n, 1)
        xb = np.broadcast_to(x[:, None], y.shape)
        mx = np.where(valid, xb, 0.0).sum(axis=0) / n_safe
        my = np.where(valid, y, 0.0).sum(axis=0) / n_safe
        dx = np.where(valid, xb - mx, 0.0)
        dy = np.where(valid, y - my, 0.0)
        cov = (dx * dy).sum(axis=0)
        var = (dx * dx).sum(axis=0)
        ok = (n >= MIN_OBS) & (var > 0.0)
        beta_vals = np.where(ok, cov / np.where(var > 0.0, var, 1.0), np.nan)

        beta = pd.Series(beta_vals, index=stocks.columns).dropna()
        beta = beta[np.isfinite(beta.to_numpy())]
        ranked = pd.DataFrame({"ticker": beta.index.astype(str), "beta": beta.to_numpy()})
        ranked = ranked.sort_values(["beta", "ticker"], kind="mergesort")

        n_leg = int(math.floor(LEG_FRACTION * len(ranked)))
        if n_leg < MIN_LEG_NAMES:
            return {}

        long_leg = ranked.iloc[:n_leg]
        short_leg = ranked.iloc[-n_leg:]
        b_low = float(long_leg["beta"].mean())
        b_high = float(short_leg["beta"].mean())

        out: dict[str, float] = {}
        for t in long_leg["ticker"]:
            out[t] = LEG_WEIGHT / n_leg
        for t in short_leg["ticker"]:
            out[t] = -LEG_WEIGHT / n_leg
        hedge = min(max(0.5 * (b_high - b_low), -HEDGE_CAP), HEDGE_CAP)
        out[HEDGE] = float(hedge)
        return out
