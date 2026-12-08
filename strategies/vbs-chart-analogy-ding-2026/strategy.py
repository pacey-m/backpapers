"""Visual Belief Score: chart-analogy long-short on S&P 500 stocks.

Paper: Ding, J., Shen, T. and Tan, L. (2026), "Human-Like and Machine Learning
from Stock Charts: Complementary or Redundant?", SSRN Working Paper.
doi:10.2139/ssrn.7730201

Rules (meta.json "rules"):
1. Rebalance on the last session of each week, using the adjusted daily closes
   of the stocks that are S&P 500 members on that date.
2. Chart vector: for a stock and an end session e, take the 20 closes from e-19
   to e and min-max scale them to [0,1]: (P - min) / (max - min). Skip the
   stock if max equals min or if any of the 20 closes is missing.
3. Query: for each current member, build the chart vector ending on the
   decision date t.
4. Analog library: the end sessions are e = t-5, t-10, t-15, ..., stepping back
   every 5 sessions, and every end session needs at least 19 earlier sessions
   of history. For each such e and each current member with complete data over
   e-19..e+5, store the chart vector ending at e. Store also the stock's
   5-session forward log return from close e to close e+5, minus the
   cross-sectional mean of those forward returns over all library stocks with
   the same e (the market-relative outcome).
5. Similarity: Euclidean distance between the 20-element vectors. For each
   query, find the 50 nearest library vectors and exclude analogs from the
   same stock whose end session is within 20 sessions of t. Since all library
   end dates are at most t-5, no future data is used.
6. VBS of the stock is the simple average of the market-relative forward
   returns of its 50 nearest analogs.
7. Rank the members with a valid VBS. Go long the top 10% in equal weights
   summing to +0.5 and short the bottom 10% in equal weights summing to -0.5,
   for a gross exposure of 1.0. All other stocks get weight 0.
8. Hold the positions until the next weekly rebalance. If fewer than 20 stocks
   have a valid VBS, hold no positions.

Implementation notes
* The library uses the whole window passed in (lookback = 500 sessions), only
  for the columns of today's price frame (current members). Library entries
  need finite, positive closes over e-19..e+5 and max > min over e-19..e.
* "Library stocks with the same e" in the cross-sectional mean means the stocks
  actually stored for that e.
* Same-stock exclusion: library rows of the query stock with e >= t-20 (i.e.
  e = t-5, t-10, t-15, t-20) are masked before choosing neighbours.
* A query whose unmasked library has fewer than 50 vectors gets no VBS.
* Decile size is floor(10% of valid stocks); ties in VBS are broken by ticker.
* Distances are computed in chunks of 100 queries with numpy; the 50 nearest
  come from np.argpartition.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20          # closes per chart vector
HORIZON = 5          # forward return horizon (sessions)
STEP = 5             # spacing of library end sessions
K_NEIGHBOURS = 50
EXCLUDE_SESSIONS = 20
DECILE = 0.10
SIDE_GROSS = 0.5
MIN_VALID = 20
CHUNK = 100


def _scale(win: np.ndarray, idx: np.ndarray) -> np.ndarray:
    """Min-max scale columns idx of a (WINDOW, m) block; returns (len(idx), WINDOW)."""
    sub = win[:, idx]
    mn = sub.min(axis=0)
    mx = sub.max(axis=0)
    return ((sub - mn) / (mx - mn)).T


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        arr = prices.to_numpy(dtype=float, copy=True)
        names = [str(c) for c in prices.columns]
        n, m = arr.shape
        t = n - 1
        if n < WINDOW + HORIZON or m == 0:
            return {}

        with np.errstate(invalid="ignore", divide="ignore"):
            # Analog library
            vecs, outs, stocks, ends = [], [], [], []
            for e in range(t - HORIZON, WINDOW - 2, -STEP):
                block = arr[e - WINDOW + 1 : e + HORIZON + 1]
                win = block[:WINDOW]
                ok = np.isfinite(block).all(axis=0)
                ok &= win.max(axis=0) > win.min(axis=0)
                ok &= (block[WINDOW - 1] > 0) & (block[-1] > 0)
                idx = np.flatnonzero(ok)
                if idx.size == 0:
                    continue
                fwd = np.log(block[-1, idx] / block[WINDOW - 1, idx])
                vecs.append(_scale(win, idx))
                outs.append(fwd - fwd.mean())
                stocks.append(idx)
                ends.append(np.full(idx.size, e))
            if not vecs:
                return {}
            lib = np.vstack(vecs)
            lib_out = np.concatenate(outs)
            lib_stock = np.concatenate(stocks)
            lib_end = np.concatenate(ends)
            if lib.shape[0] < K_NEIGHBOURS:
                return {}

            # Queries
            qwin = arr[n - WINDOW :]
            qok = np.isfinite(qwin).all(axis=0) & (qwin.max(axis=0) > qwin.min(axis=0))
            q_idx = np.flatnonzero(qok)
            if q_idx.size < MIN_VALID:
                return {}
            queries = _scale(qwin, q_idx)

        lib_sq = (lib ** 2).sum(axis=1)
        recent = lib_end >= t - EXCLUDE_SESSIONS
        vbs = np.full(q_idx.size, np.nan)
        for start in range(0, q_idx.size, CHUNK):
            q = queries[start : start + CHUNK]
            qs = q_idx[start : start + CHUNK]
            d = (q ** 2).sum(axis=1)[:, None] + lib_sq[None, :] - 2.0 * (q @ lib.T)
            mask = recent[None, :] & (lib_stock[None, :] == qs[:, None])
            d = np.where(mask, np.inf, d)
            enough = (~mask).sum(axis=1) >= K_NEIGHBOURS
            nn = np.argpartition(d, K_NEIGHBOURS - 1, axis=1)[:, :K_NEIGHBOURS]
            score = lib_out[nn].mean(axis=1)
            vbs[start : start + CHUNK] = np.where(enough, score, np.nan)

        pairs = [(names[j], float(v)) for j, v in zip(q_idx, vbs) if np.isfinite(v)]
        if len(pairs) < MIN_VALID:
            return {}
        k = int(len(pairs) * DECILE)
        if k < 1:
            return {}
        longs = sorted(pairs, key=lambda p: (-p[1], p[0]))[:k]
        shorts = sorted(pairs, key=lambda p: (p[1], p[0]))[:k]

        out: dict[str, float] = {}
        for name, _ in longs:
            out[name] = SIDE_GROSS / k
        for name, _ in shorts:
            out[name] = -SIDE_GROSS / k
        return out
