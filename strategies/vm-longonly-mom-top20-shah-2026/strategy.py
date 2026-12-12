"""Variance-managed long-only top-20 momentum.

Paper: Shah, M. (2026), "A Simulation Gate Fails for Variance-Managed Long-Only
Momentum on NSE Data", Zenodo. doi:10.5281/zenodo.25047508

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using the current S&P 500
   members that have at least 253 sessions of price history in the window.
2. Momentum signal for each stock: total return from the close 252 sessions ago
   to the close 21 sessions ago (12-month return skipping the most recent month).
3. Select the 20 stocks with the highest momentum; each gets a base weight of
   1/20 (unscaled book fully invested, long only).
4. Book volatility: compute the daily returns of an equal-weighted portfolio of
   the 20 selected stocks over the last 126 sessions (using each stock's own
   daily close-to-close returns, rebalanced daily to equal weights), take their
   standard deviation and annualise it by multiplying by sqrt(252).
5. Exposure multiplier = min(1, 0.20 / annualised book volatility). If the
   volatility cannot be computed or is zero, use a multiplier of 1.
6. Final weight of each selected stock = (1/20) x multiplier; all other stocks
   get weight 0. Any capital not invested stays in cash, which earns nothing.
   There is no leverage and no short position.

Implementation notes
* A stock is eligible when its closes at t, t-21 and t-252 (rows -1, -22 and
  -253 of the window) are all present and positive; a stock that listed within
  the window has NaN at t-252 and is skipped.
* Ties in momentum are broken by ticker (alphabetical) so the choice is
  deterministic.
* If fewer than 20 stocks are eligible, the available N stocks get 1/N each.
* Book volatility: daily simple returns of the selected stocks over the last
  126 sessions, averaged across stocks each day (NaNs ignored), standard
  deviation with ddof=1, times sqrt(252). Days where no selected stock has a
  return are dropped; with fewer than 2 valid days the multiplier is 1.
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LAG = 252
SKIP = 21
TOP_N = 20
VOL_WINDOW = 126
TARGET_VOL = 0.20
ANNUAL = 252


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_LAG + 1:
            return {}

        p_now = prices.iloc[-1]
        p_skip = prices.iloc[-1 - SKIP]
        p_old = prices.iloc[-1 - LONG_LAG]
        valid = p_now.notna() & p_skip.notna() & p_old.notna() & (p_old > 0) & (p_now > 0)
        mom = (p_skip[valid] / p_old[valid] - 1.0)
        mom = mom[np.isfinite(mom.to_numpy(dtype=float))]
        if mom.empty:
            return {}

        ranked = pd.DataFrame({"ticker": mom.index.astype(str), "mom": mom.to_numpy(dtype=float)})
        ranked = ranked.sort_values(["mom", "ticker"], ascending=[False, True], kind="mergesort")
        selected = list(ranked["ticker"].iloc[:TOP_N])
        n = len(selected)
        if n == 0:
            return {}

        window = prices[selected].iloc[-(VOL_WINDOW + 1):]
        rets = window / window.shift(1) - 1.0
        rets = rets.iloc[1:].replace([np.inf, -np.inf], np.nan)
        book = rets.mean(axis=1, skipna=True).dropna()

        multiplier = 1.0
        if len(book) >= 2:
            vol = float(book.std(ddof=1)) * math.sqrt(ANNUAL)
            if math.isfinite(vol) and vol > 0.0:
                multiplier = min(1.0, TARGET_VOL / vol)

        w = multiplier / n
        return {t: float(w) for t in selected}
