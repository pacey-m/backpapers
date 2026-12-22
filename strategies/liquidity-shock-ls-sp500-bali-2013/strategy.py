"""Liquidity shock long-short (Roll-spread proxy, S&P 500).

Paper: Bali, T. G., Peng, L., Shen, Y. and Tang, Y. (2013), "Liquidity Shocks
and Stock Market Reactions", Review of Financial Studies. doi:10.1093/rfs/hht074

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide at the last session
   of each month.
2. For each stock, compute daily simple returns. Illiquidity proxy for a
   21-session window = Roll spread = 2*sqrt(max(-cov(r_t, r_{t-1}), 0)), where
   cov is the sample covariance of consecutive daily returns inside the window.
3. Current illiquidity = Roll spread over the last 21 sessions. Baseline = mean
   of the Roll spreads of the 12 preceding non-overlapping 21-session windows
   (sessions 22 to 273 back).
4. Liquidity shock = (baseline - current) / baseline. A positive value means
   liquidity improved. Skip stocks with missing prices in the window or a
   baseline of 0.
5. Rank stocks by shock. Go long the top quintile and short the bottom quintile,
   equal-weighted: +1.0 total long and -1.0 total short (gross 2.0).
6. Hold for one month, then re-rank at the next month-end.

Implementation notes
* The last 274 closes give 273 daily simple returns, split into 13
  consecutive non-overlapping blocks of 21 returns. The most recent block is
  the "current" window; the 12 before it form the baseline.
* Within each block, cov(r_t, r_{t-1}) is the sample covariance (ddof=1) of
  the 20 pairs of consecutive returns inside the block.
* A stock is skipped unless all 274 closes are present, finite and positive,
  and its baseline is finite and non-zero.
* Quintile size = floor(number of valid stocks / 5). Ties in the shock are
  broken by ticker (alphabetical), deterministically.
* The engine's forced first decision (not a month-end) is treated like any
  other decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 21          # returns per window
N_BASELINE = 12      # preceding windows in the baseline
N_WINDOWS = N_BASELINE + 1
N_RETURNS = WINDOW * N_WINDOWS   # 273
N_PRICES = N_RETURNS + 1         # 274
QUANTILES = 5
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < N_PRICES:
            return {}
        window = prices.iloc[-N_PRICES:]
        values = window.to_numpy(dtype=float)
        ok = np.all(np.isfinite(values) & (values > 0.0), axis=0)
        if not ok.any():
            return {}
        tickers = window.columns[ok]
        p = values[:, ok]

        rets = p[1:] / p[:-1] - 1.0                       # (273, N)
        blocks = rets.reshape(N_WINDOWS, WINDOW, -1)      # chronological blocks
        x = blocks[:, 1:, :]                              # r_t
        y = blocks[:, :-1, :]                             # r_{t-1}
        n_pairs = WINDOW - 1
        cov = ((x - x.mean(axis=1, keepdims=True))
               * (y - y.mean(axis=1, keepdims=True))).sum(axis=1) / (n_pairs - 1)
        roll = 2.0 * np.sqrt(np.maximum(-cov, 0.0))       # (13, N)

        current = roll[-1]
        baseline = roll[:-1].mean(axis=0)
        valid = np.isfinite(baseline) & (baseline != 0.0) & np.isfinite(current)
        safe_base = np.where(valid, baseline, 1.0)
        shock = pd.Series((baseline - current) / safe_base, index=tickers)[valid]
        shock = shock[np.isfinite(shock.to_numpy())]

        q = len(shock) // QUANTILES
        if q == 0:
            return {}
        shock = shock.sort_index()
        longs = shock.sort_values(ascending=False, kind="mergesort").index[:q]
        shorts = shock.sort_values(ascending=True, kind="mergesort").index[:q]

        w = LEG_GROSS / q
        out: dict[str, float] = {str(t): float(w) for t in longs}
        for t in shorts:
            out[str(t)] = float(-w)
        return out
