"""Visual peer return reversal (price-path similarity proxy).

Paper: Cao, J., Goyal, A., Yang, R., Zhan, X. and Zhang, Q. (2026), "When
Charts Help and Mislead: Visual Peer Effects in Stock Markets", SSRN working
paper. doi:10.2139/ssrn.7812722

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide on the last session
   of each week.
2. Use stocks with a full 60-session close history. For each, build the
   normalized price path of the last 60 closes, each divided by the first
   close of the window.
3. Compute the Pearson correlation between every pair of stocks' 60-session
   normalized price paths (the correlation of price levels over the window).
4. For each stock, the visual peers are the 10 other stocks with the highest
   path correlation.
5. Peer signal: the equal-weighted average of the peers' simple returns over
   the last 5 sessions.
6. Rank stocks by peer signal. Go long the bottom decile (lowest peer return)
   with equal weights summing to +1.0, and short the top decile (highest peer
   return) with equal weights summing to -1.0. Gross exposure is 2.
7. Hold until the next weekly rebalance. All other stocks get weight 0.

Implementation notes
* lookback = 60: the window is exactly the last 60 closes, ending at and
  including the decision date. Stocks with any NaN in it are dropped.
* Stocks whose 60-session path is constant (zero variance) have an undefined
  correlation and are also dropped.
* A stock's own correlation (the diagonal) is set to -inf so it is never its
  own peer.
* The 5-session return is close[t] / close[t-5] - 1, from the same window.
* Decile size is floor(N / 10) stocks (at least 1). Ties in correlation and in
  the peer signal are broken by ticker (columns are sorted alphabetically and
  stable sorts are used).
* Per the extraction notes: if fewer than 100 stocks are valid, return None
  (keep the previous positions). The engine still sells stocks that left the
  index.
* The engine's forced first decision is not a week-end; it is handled the same
  way as any other decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 60
N_PEERS = 10
RET_SESSIONS = 5
DECILE = 10
MIN_STOCKS = 100


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices.iloc[-WINDOW:]
        if len(window) < WINDOW:
            return None
        window = window.loc[:, window.notna().all()]
        window = window[sorted(window.columns)]

        # Normalized price paths (divided by the first close of the window).
        paths = window.to_numpy(dtype=float)
        first = paths[0]
        ok = np.isfinite(first) & (first > 0)
        paths = paths[:, ok] / first[ok]
        tickers = np.asarray(window.columns)[ok]

        # Drop constant paths (correlation undefined).
        centred = paths - paths.mean(axis=0)
        norms = np.sqrt((centred ** 2).sum(axis=0))
        ok = norms > 0
        centred, norms, tickers = centred[:, ok], norms[ok], tickers[ok]
        paths = paths[:, ok]
        n = len(tickers)
        if n < MIN_STOCKS:
            return None

        # Pearson correlation of the paths, own correlation excluded.
        z = centred / norms
        corr = z.T @ z
        np.fill_diagonal(corr, -np.inf)

        # Top-10 peers per stock (stable sort: ties broken by ticker order).
        peers = np.argsort(-corr, axis=1, kind="stable")[:, :N_PEERS]

        # Peer signal: mean 5-session simple return of the peers.
        ret5 = paths[-1] / paths[-1 - RET_SESSIONS] - 1.0
        signal = ret5[peers].mean(axis=1)

        # Rank by signal, ties broken by ticker (stable sort on sorted tickers).
        order = np.argsort(signal, kind="stable")
        k = max(1, n // DECILE)
        longs = tickers[order[:k]]
        shorts = tickers[order[-k:]]

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = 1.0 / k
        for t in shorts:
            out[str(t)] = -1.0 / k
        return out
