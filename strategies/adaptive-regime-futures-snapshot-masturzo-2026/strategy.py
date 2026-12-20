"""Adaptive macro-regime equity futures allocation (snapshot).

Paper: "Snapshots of Adaptive Macro Regimes for Dynamic Equity Allocation",
derived from original PMR research by J. Masturzo, O. Shakernia and A. Pickard,
Practical Applications (2026). doi:10.3905/snp.2026.jpm.068

Rules (meta.json "rules"):
1. Universe: trade only ES=F. ZN=F, ZB=F, CL=F, HG=F and GC=F are signal inputs
   and always have weight 0.
2. Decide at each month-end. Month-end decision dates are the last session of
   each month in the available history.
3. Compute six indicator values s_i(t), each in {-1,+1}:
   (1) ES 252-session return > 0 gives +1, else -1.
   (2) HG/GC ratio 63-session change > 0 gives +1, else -1.
   (3) CL 126-session return > 0 gives +1, else -1.
   (4) ZN 63-session return < 0 gives +1 (rising yields mean growth), else -1.
   (5) ZB minus ZN 63-session return difference < 0 gives +1, else -1.
   (6) ES 21-session realized volatility below its median over the past 252
       sessions gives +1, else -1.
4. Efficacy weights: for each indicator, take the past month-end dates inside
   the last 504 sessions whose next-month return (next month-end minus current
   month-end, ES return) is already known. Compute the Pearson correlation c_i
   between s_i at those dates and the following one-month ES return. Require at
   least 12 such observations, otherwise stay flat.
5. Set w_i = c_i, so an indicator with negative recent efficacy is flipped.
   Composite score S = sum(w_i * s_i(t)) / sum(|w_i|), which lies in [-1,1].
   If sum(|w_i|) is 0, hold 0.
6. Target ES=F weight = S, so the position is long, short or partial. Gross
   exposure is at most 1. All other weights are 0.
7. Expected to be net short or well below fully long a substantial part of the
   time, when the score is negative or small.

Implementation notes
* Prices are back-adjusted futures settlements, so every signal uses returns or
  ratios (P[t] / P[t-k] - 1). The HG/GC change is the percent change of the
  ratio of the two back-adjusted series.
* Realized volatility = sample standard deviation (ddof=1) of the last 21 daily
  ES returns; its median is taken over the last 252 values (the current one
  included).
* Past month-ends are the last session of each calendar month in the window.
  The decision date counts as a month-end only when ctx.is_month_end (the
  engine's forced first decision is not one), so an observation pair is two
  consecutive completed month-ends, the later one at or before t.
* "Inside the last 504 sessions" = the earlier month-end of the pair lies in
  the last 504 rows of the window.
* A past month-end is skipped for an indicator whose lookback is not available
  there (lookback = 700 rows, so the earliest observations lack the 252-session
  history of indicators 1 and 6).
* "Require at least 12 observations, otherwise stay flat" is read literally:
  if any indicator has fewer than 12 usable observations, ES=F weight is 0.
  If the current value of any indicator is unavailable, also flat.
* A correlation that is undefined (constant signal or constant returns over the
  observations) is set to 0, so that indicator gets no weight.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "ES=F"
EFFICACY_WINDOW = 504
MIN_OBS = 12
ES_TREND = 252
RATIO_LOOKBACK = 63
CL_LOOKBACK = 126
BOND_LOOKBACK = 63
VOL_WINDOW = 21
VOL_MEDIAN_WINDOW = 252


def _ret(series: pd.Series, k: int) -> pd.Series:
    return series / series.shift(k) - 1.0


def _sig(value: pd.Series) -> pd.Series:
    """+1 where value > 0, -1 otherwise, NaN where value is unavailable."""
    arr = value.to_numpy(dtype=float)
    out = np.where(np.isnan(arr), np.nan, np.where(arr > 0.0, 1.0, -1.0))
    return pd.Series(out, index=value.index)


def _corr(x: np.ndarray, y: np.ndarray) -> float:
    xs = x - x.mean()
    ys = y - y.mean()
    denom = float(np.sqrt((xs ** 2).sum() * (ys ** 2).sum()))
    if not np.isfinite(denom) or denom <= 0.0:
        return 0.0
    c = float((xs * ys).sum()) / denom
    return c if np.isfinite(c) else 0.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "ZB=F", "CL=F", "HG=F", "GC=F"]
    rebalance = "M"
    lookback = 700

    def _flat(self) -> dict[str, float]:
        return {t: 0.0 for t in self.universe}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        es = prices["ES=F"].astype(float)
        zn = prices["ZN=F"].astype(float)
        zb = prices["ZB=F"].astype(float)
        cl = prices["CL=F"].astype(float)
        ratio = prices["HG=F"].astype(float) / prices["GC=F"].astype(float)

        vol = _ret(es, 1).rolling(VOL_WINDOW).std()
        vol_median = vol.rolling(VOL_MEDIAN_WINDOW).median()
        zn_ret = _ret(zn, BOND_LOOKBACK)
        zb_ret = _ret(zb, BOND_LOOKBACK)

        signals = pd.concat(
            [
                _sig(_ret(es, ES_TREND)),
                _sig(_ret(ratio, RATIO_LOOKBACK)),
                _sig(_ret(cl, CL_LOOKBACK)),
                _sig(-zn_ret),
                _sig(-(zb_ret - zn_ret)),
                _sig(vol_median - vol),
            ],
            axis=1,
        ).to_numpy(dtype=float)

        n = len(prices)
        current = signals[-1]
        if np.isnan(current).any():
            return self._flat()

        # Completed month-end positions in the window.
        idx = prices.index
        key = np.asarray(idx.year * 12 + idx.month)
        ends = list(np.flatnonzero(key[1:] != key[:-1]))
        if ctx.is_month_end:
            ends.append(n - 1)

        es_arr = es.to_numpy(dtype=float)
        starts, fwds = [], []
        for k in range(len(ends) - 1):
            p, q = ends[k], ends[k + 1]
            if p < n - EFFICACY_WINDOW:
                continue
            fwd = es_arr[q] / es_arr[p] - 1.0
            if np.isfinite(fwd):
                starts.append(p)
                fwds.append(fwd)
        if len(starts) < MIN_OBS:
            return self._flat()
        starts_arr = np.array(starts, dtype=int)
        fwd_arr = np.array(fwds, dtype=float)

        coefs = np.zeros(signals.shape[1])
        for i in range(signals.shape[1]):
            x = signals[starts_arr, i]
            valid = ~np.isnan(x)
            if int(valid.sum()) < MIN_OBS:
                return self._flat()
            coefs[i] = _corr(x[valid], fwd_arr[valid])

        total = float(np.abs(coefs).sum())
        if not np.isfinite(total) or total <= 0.0:
            return self._flat()
        score = float((coefs * current).sum()) / total
        if not np.isfinite(score):
            return self._flat()
        score = max(-1.0, min(1.0, score))

        out = self._flat()
        out[TRADED] = float(score)
        return out
