"""Momentum winners against a beta-matched benchmark portfolio.

Paper: Noguer Alonso, M. (2026), "Low Risk, Momentum and the Choice of
Benchmark", Zenodo. doi:10.5281/zenodo.25396173

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Decide at
   the last session of each month.
2. Market proxy: the daily equal-weighted mean return of the current members
   over the past 252 sessions.
3. Momentum score: cumulative return from 252 sessions ago to 21 sessions ago
   (12-1 months, skipping the latest month). Drop stocks with missing data over
   the window.
4. Beta: for each stock, the OLS slope of its daily returns on the market proxy
   returns over the past 252 sessions.
5. Winners: top 10% of stocks by momentum score. Compute their mean beta, b_W.
6. Comparison pool: all stocks outside the top 30% of momentum (the bottom
   70%). Within the pool, rank by absolute difference |beta - b_W| and pick the
   closest 10% of the full universe count (same number of names as the winner
   decile).
7. Weights: +1.0 total spread equally over the winners, -1.0 total spread
   equally over the beta-matched comparison names (gross exposure 2,
   dollar-neutral). All other stocks get 0.
8. Hold until the next month-end, then recompute everything.

Implementation notes
* lookback = 253 rows: the decision date plus 252 earlier sessions, giving 252
  daily returns. Momentum is close[t-21] / close[t-252] - 1.
* Daily returns are simple returns, close / previous close - 1.
* Market proxy: each day, the mean of the returns of all of today's member
  columns that have a return that day (NaNs skipped).
* Valid stocks: members with a positive price on every one of the 253 rows; the
  rest are dropped. N is the number of valid stocks. If N < 20, or the window is
  short, or the market proxy has no variance, return None (no change).
* Names per leg k = max(1, round(0.1 * N)), with halves rounded up. The top 30%
  is the first round(0.3 * N) names (halves rounded up) of the momentum ranking;
  the pool is the rest.
* Beta = cov(r_i, r_m) / var(r_m) over the 252 daily returns.
* Ties are broken by ticker (alphabetical), both in the momentum ranking and in
  the |beta - b_W| ranking.
* Per-name weights are scaled by (1 - 1e-12) so that floating-point rounding
  cannot push gross exposure above the engine's 2.0 limit.
* The engine's forced first decision is not a month-end; the rules are applied
  to it in the same way.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252          # sessions of daily returns for beta and market proxy
SKIP = 21             # skip the latest month in the momentum score
DECILE = 0.10
TOP_EXCLUDE = 0.30
MIN_STOCKS = 20
FP_GUARD = 1.0 - 1e-12


def _round_half_up(x: float) -> int:
    return int(math.floor(x + 0.5))


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1:
            return None
        window = prices.iloc[-(WINDOW + 1):]

        rets = (window / window.shift(1) - 1.0).iloc[1:]
        market = rets.mean(axis=1, skipna=True)
        if market.isna().any():
            return None

        valid_mask = (window.notna() & (window > 0)).all(axis=0)
        valid = [c for c in window.columns if bool(valid_mask[c])]
        n = len(valid)
        if n < MIN_STOCKS:
            return None

        px = window[valid]
        mom = px.iloc[-(SKIP + 1)] / px.iloc[0] - 1.0

        r = rets[valid].to_numpy(dtype=float)
        m = market.to_numpy(dtype=float)
        m_dm = m - m.mean()
        var_m = float((m_dm ** 2).sum())
        if var_m <= 0.0 or not np.isfinite(var_m):
            return None
        beta_vals = ((r - r.mean(axis=0)) * m_dm[:, None]).sum(axis=0) / var_m
        beta = pd.Series(beta_vals, index=valid)

        table = pd.DataFrame({"ticker": valid, "mom": mom.to_numpy(dtype=float),
                              "beta": beta.to_numpy(dtype=float)})
        table = table[np.isfinite(table["mom"]) & np.isfinite(table["beta"])]
        if len(table) < MIN_STOCKS:
            return None
        n = len(table)
        k = max(1, _round_half_up(DECILE * n))
        n_top = _round_half_up(TOP_EXCLUDE * n)

        ranked = table.sort_values(["mom", "ticker"], ascending=[False, True], kind="mergesort")
        winners = ranked.iloc[:k]
        b_w = float(winners["beta"].mean())

        pool = ranked.iloc[n_top:].copy()
        pool["dist"] = (pool["beta"] - b_w).abs()
        matched = pool.sort_values(["dist", "ticker"], ascending=[True, True], kind="mergesort").iloc[:k]

        w_long = FP_GUARD / len(winners)
        w_short = -FP_GUARD / len(matched)
        out: dict[str, float] = {}
        for t in winners["ticker"]:
            out[str(t)] = float(w_long)
        for t in matched["ticker"]:
            out[str(t)] = float(w_short)
        return out
