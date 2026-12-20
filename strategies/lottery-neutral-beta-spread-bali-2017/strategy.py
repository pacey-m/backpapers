"""Lottery-neutralised beta spread (low minus high beta within MAX groups).

Paper: Bali, T. G., Brown, S. J., Murray, S. and Tang, Y. (2017), "A
Lottery-Demand-Based Explanation of the Beta Anomaly", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109017000928

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each month-end decision date. Use daily adjusted
   closes and daily simple returns. The market return is the equal-weighted
   average return of all current members that day (no extra ticker needed).
2. Beta: for each stock with full data, regress its daily returns on the market
   return over the last 252 sessions. Beta is the OLS slope. Skip stocks with
   fewer than 200 valid observations.
3. Lottery demand (MAX): the average of the 5 highest daily returns of the stock
   over the last 21 sessions.
4. At each month-end, sort stocks into 5 quintiles by MAX. Within each MAX
   quintile, rank stocks by beta. Go long the lowest-beta 30% and short the
   highest-beta 30% of that quintile.
5. Weights: equal weight within each leg and each MAX quintile, so each quintile
   contributes equally. Total long weight is +1.0 and total short weight is -1.0
   (dollar-neutral, gross 2.0).
6. Hold until the next month-end, when the portfolio is rebuilt. Any stock that
   leaves the universe gets weight 0.

Implementation notes
* Daily returns are p_t / p_{t-1} - 1; a return is missing when either price is
  missing (no filling). The market return each day is the mean of all available
  member returns that day.
* Beta uses the last 252 daily returns. A stock is eligible with at least 200
  valid returns in that window (missing days are dropped from its regression);
  the OLS slope is computed on the stock's valid days only.
* MAX uses the last 21 daily returns and requires all 21 to be valid.
* Quintiles are formed by position in the MAX ranking (ties broken by ticker):
  quintile = floor(5 * position / N). Within a quintile, the leg size is
  floor(30% of its stocks); beta ties are broken by ticker.
* Extraction note: a quintile with fewer than 10 stocks is skipped and the
  remaining quintiles are renormalised so each leg still sums to 1.
* Each stock in a leg gets 1 / (number of used quintiles * leg size).
* The engine's forced first decision is not a month-end; the portfolio is built
  the same way there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BETA_WINDOW = 252
MIN_OBS = 200
MAX_WINDOW = 21
MAX_TOP = 5
N_QUINTILES = 5
TAIL = 0.30
MIN_QUINTILE_SIZE = 10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = (prices / prices.shift(1) - 1.0).replace([np.inf, -np.inf], np.nan)
        rets = rets.iloc[-BETA_WINDOW:]
        if len(rets) < MAX_WINDOW:
            return {}
        market = rets.mean(axis=1)

        r = rets.to_numpy(dtype=float)
        m = market.to_numpy(dtype=float)[:, None]
        mask = ~np.isnan(r) & ~np.isnan(m)
        n = mask.sum(axis=0)
        with np.errstate(divide="ignore", invalid="ignore"):
            mx = np.where(mask, m, 0.0).sum(axis=0) / n
            my = np.where(mask, r, 0.0).sum(axis=0) / n
            dx = np.where(mask, m - mx, 0.0)
            dy = np.where(mask, r - my, 0.0)
            sxx = (dx ** 2).sum(axis=0)
            sxy = (dx * dy).sum(axis=0)
            beta = np.where((n >= MIN_OBS) & (sxx > 0.0), sxy / sxx, np.nan)

        last = r[-MAX_WINDOW:]
        full = ~np.isnan(last).any(axis=0)
        top = np.sort(np.where(full, last, 0.0), axis=0)[-MAX_TOP:]
        lottery = np.where(full, top.mean(axis=0), np.nan)

        df = pd.DataFrame({"max": lottery, "beta": beta}, index=rets.columns)
        df = df[np.isfinite(df["max"]) & np.isfinite(df["beta"])].sort_index()
        total = len(df)
        if total == 0:
            return {}

        df = df.sort_values("max", kind="mergesort")
        df["q"] = (np.arange(total) * N_QUINTILES) // total

        legs: list[tuple[list[str], list[str]]] = []
        for q in range(N_QUINTILES):
            group = df[df["q"] == q]
            if len(group) < MIN_QUINTILE_SIZE:
                continue
            k = int(math.floor(TAIL * len(group)))
            if k < 1:
                continue
            ranked = group.sort_index().sort_values("beta", kind="mergesort")
            legs.append((list(ranked.index[:k]), list(ranked.index[-k:])))

        if not legs:
            return {}
        out: dict[str, float] = {}
        n_legs = len(legs)
        for longs, shorts in legs:
            for t in longs:
                out[str(t)] = out.get(str(t), 0.0) + 1.0 / (n_legs * len(longs))
            for t in shorts:
                out[str(t)] = out.get(str(t), 0.0) - 1.0 / (n_legs * len(shorts))
        return {t: float(w) for t, w in out.items()}
