"""Adaptive macro-regime timing of equity exposure (price-based proxy).

Paper: Masturzo, J., Shakernia, O. and Pickard, A. (2026), "Adaptive Macro
Regimes for Dynamic Equity Allocation", The Journal of Portfolio Management.
doi:10.3905/jpm.2026.059

Rules (meta.json "rules"):
1. Decision at the last session of each month using month-end adjusted closes.
   Only SPY gets non-zero weight; the rest is cash (no interest).
2. Build six risk-on indicator ratios from month-end closes: HYG/IEF (credit),
   TLT/SHY inverted, i.e. SHY/TLT (curve/rate-expectations proxy), XLY/XLP,
   XLI/XLU, EEM/SPY, and DBC/UUP (commodity strength versus dollar). Higher
   means risk-on.
3. For each indicator i, x_i,t = log change of the ratio over the last 2 months.
   Standardise to z_i,t = (x_i,t - mean) / std, using the trailing 12 month-end
   observations of x_i including t.
4. Adaptive weights: for each i, compute the correlation over the last 12 months
   between x_i,s and SPY's return over month s+1 (only pairs where s+1 <= t).
   Set w_i = max(corr, 0). Normalise the w_i to sum to 1; if all are zero use
   equal weights 1/6.
5. Composite level S_t = sum_i w_i * z_i,t. Change dS_t = S_t - S_{t-3}, where
   S_{t-3} is computed with the same current weights on z from three months
   earlier.
6. Regime: expansion if S>0 and dS>0; slowdown if S>0 and dS<=0; contraction if
   S<=0 and dS<=0; recovery if S<=0 and dS>0.
7. For every past month s in the available history (with SPY return known for
   s+1), classify the regime using the same procedure and the current weights.
   Expected return for the current regime = mean of SPY's next-month return
   over past months in the same regime.
8. If the current regime has at least 4 past observations and its mean
   next-month return is above 0, target SPY weight = 1.0. If the mean is at or
   below 0, target SPY weight = 0 (cash). If fewer than 4 observations, hold
   SPY at 0.5.
9. No shorting and no leverage. Hold the target until the next month-end.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the last row (at the engine's forced first decision,
  which is not a month-end, the latest close stands in for it).
* GLD is in the universe (meta.instruments) but unused; it always gets 0.
* The 12-month std is the sample std (ddof=1); where it is zero, z = 0.
  A correlation with a zero-variance input counts as 0.
* Until there are 12 z observations, 12 complete correlation pairs and a
  defined S_{t-3} (about 16 month-ends), the strategy holds cash (SPY = 0).
* The 12 correlation pairs use s = t-12 .. t-1 (SPY's return over month s+1 is
  then known). The month t itself has no known forward return and is excluded
  from the regime sample.
* Historical S and regimes are recomputed with the current weights on every
  decision date (no stored state).
* lookback = 700 sessions (about 33 month-ends), the engine's practical maximum.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

INDICATORS = [
    ("HYG", "IEF"),
    ("SHY", "TLT"),
    ("XLY", "XLP"),
    ("XLI", "XLU"),
    ("EEM", "SPY"),
    ("DBC", "UUP"),
]
CHANGE_MONTHS = 2
Z_WINDOW = 12
CORR_WINDOW = 12
DS_LAG = 3
MIN_OBS = 4
PARTIAL_WEIGHT = 0.5


def _regime(s: float, ds: float) -> float:
    if not (np.isfinite(s) and np.isfinite(ds)):
        return np.nan
    if s > 0:
        return 0.0 if ds > 0 else 1.0   # expansion / slowdown
    return 3.0 if ds > 0 else 2.0       # recovery / contraction


class Strategy(BaseStrategy):
    universe = ["SPY", "HYG", "IEF", "SHY", "TLT", "XLY", "XLP",
                "XLI", "XLU", "EEM", "DBC", "GLD", "UUP"]
    rebalance = "M"
    lookback = 700

    def _out(self, spy_weight: float) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        out["SPY"] = float(spy_weight)
        return out

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        n = len(month_end)
        t = n - 1

        log_ratio = pd.DataFrame(
            {f"{a}/{b}": np.log(month_end[a] / month_end[b]) for a, b in INDICATORS}
        )
        x = log_ratio - log_ratio.shift(CHANGE_MONTHS)
        mean = x.rolling(Z_WINDOW).mean()
        std = x.rolling(Z_WINDOW).std()
        z_raw = ((x - mean) / std).to_numpy()
        mean_a, std_a = mean.to_numpy(), std.to_numpy()
        z = np.where(np.isfinite(mean_a) & (std_a == 0.0), 0.0, z_raw)
        z = np.where(np.isfinite(z), z, np.nan)

        spy_ret = month_end["SPY"].pct_change().to_numpy()
        fwd = np.full(n, np.nan)
        fwd[:-1] = spy_ret[1:]          # SPY return over month s+1

        # Adaptive weights from pairs s = t-12 .. t-1.
        lo = t - CORR_WINDOW
        if lo < 0:
            return self._out(0.0)
        xa = x.to_numpy()[lo:t]
        fa = fwd[lo:t]
        if not (np.all(np.isfinite(xa)) and np.all(np.isfinite(fa))):
            return self._out(0.0)
        w = np.zeros(len(INDICATORS))
        for i in range(len(INDICATORS)):
            xi = xa[:, i]
            if np.std(xi) > 0.0 and np.std(fa) > 0.0:
                c = float(np.corrcoef(xi, fa)[0, 1])
                w[i] = max(c, 0.0) if np.isfinite(c) else 0.0
        total = w.sum()
        w = w / total if total > 0.0 else np.full(len(INDICATORS), 1.0 / len(INDICATORS))

        valid = np.all(np.isfinite(z), axis=1)
        s_level = np.where(valid, np.nan_to_num(z) @ w, np.nan)
        ds = np.full(n, np.nan)
        ds[DS_LAG:] = s_level[DS_LAG:] - s_level[:-DS_LAG]
        regimes = np.array([_regime(s_level[k], ds[k]) for k in range(n)])

        current = regimes[t]
        if not np.isfinite(current):
            return self._out(0.0)

        past = (regimes[:t] == current) & np.isfinite(fwd[:t])
        if int(past.sum()) < MIN_OBS:
            return self._out(PARTIAL_WEIGHT)
        expected = float(fwd[:t][past].mean())
        return self._out(1.0 if expected > 0.0 else 0.0)
