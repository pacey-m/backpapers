"""Rolling variance-ratio regime trading in precious metal futures.

Paper: Urquhart, A. (2016), "How predictable are precious metal returns?",
European Journal of Finance. doi:10.1080/1351847x.2016.1204334
(The paper only tests for predictability; the trading rule below is ours.)

Rules (meta.json "rules"):
1. Universe: GC=F, SI=F, PL=F. Decide on the last session of each week.
2. For each metal, take daily log returns r_t from the back-adjusted futures
   prices over the last 250 sessions (n = 250).
3. Compute the q = 5 variance ratio: VR = Var(overlapping 5-day sums of r) /
   (5 * Var(daily r)), with sample mean removed.
4. Compute the heteroskedasticity-robust Lo-MacKinlay z-statistic of VR on the
   same window: z = (VR-1)/sqrt(theta), with
   theta = sum_{j=1..q-1} [2(q-j)/q]^2 * delta_j, and
   delta_j = sum_{t=j+1..n} (e_t^2 * e_{t-j}^2) / (sum e_t^2)^2,
   where e_t = r_t - mean(r).
5. Regime: if z > 1.645, trend regime. If z < -1.645, reversal regime.
   Otherwise neutral.
6. Trend regime: signal = sign of the cumulative return over the last 20
   sessions (long if positive, short if negative).
7. Reversal regime: signal = minus the sign of the cumulative return over the
   last 5 sessions (short after a rise, long after a fall).
8. Neutral regime: signal = 0 (flat).
9. Target weight of each metal = signal / 3, so gross exposure is at most 1 and
   the rest is cash. Weights are recomputed every week and each position is
   replaced by the new target.
10. Expected to be flat in a meaningful share of weeks.

Implementation notes
* Log returns of back-adjusted prices (ratios, never levels). The window is the
  last 251 closes -> 250 log returns; fewer than 251 valid closes -> flat.
* Variances use the demeaned returns e_t with ddof=0: Var(daily) = mean(e^2);
  the overlapping 5-day sums are rolling sums of e over the same window (246
  sums), and their variance is the mean of their squares after removing their
  own mean (ddof=0). This is the simplest reading of "sample mean removed".
* Cumulative returns over the last 20 / 5 sessions are sums of the last 20 / 5
  log returns; a cumulative return of exactly 0 gives signal 0.
* delta_j carries no factor n: with it, z would need a sqrt(n) in the numerator.
  (An earlier version had the factor without the root, so |z| was about 16 times
  too small and the strategy never traded.)
* Zero variance or non-positive theta -> neutral regime (flat).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N = 250
Q = 5
Z_CRIT = 1.645
TREND_LOOKBACK = 20
REVERSAL_LOOKBACK = 5
SCALE = 1.0 / 3.0


def _z_stat(r: np.ndarray) -> float | None:
    """Heteroskedasticity-robust Lo-MacKinlay z of the q-period variance ratio."""
    n = len(r)
    e = r - r.mean()
    e2 = e ** 2
    sum_e2 = float(e2.sum())
    var1 = sum_e2 / n
    if not var1 > 0.0:
        return None
    sums = np.convolve(e, np.ones(Q), mode="valid")  # overlapping q-day sums
    sums_c = sums - sums.mean()
    var_q = float((sums_c ** 2).mean())
    vr = var_q / (Q * var1)
    theta = 0.0
    for j in range(1, Q):
        delta_j = float((e2[j:] * e2[:-j]).sum()) / (sum_e2 ** 2)
        theta += (2.0 * (Q - j) / Q) ** 2 * delta_j
    if not theta > 0.0:
        return None
    z = (vr - 1.0) / math.sqrt(theta)
    return z if math.isfinite(z) else None


class Strategy(BaseStrategy):
    universe = ["GC=F", "SI=F", "PL=F"]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            px = prices[t].iloc[-(N + 1):].to_numpy(dtype=float)
            if len(px) < N + 1 or not np.all(np.isfinite(px)) or np.any(px <= 0.0):
                out[t] = 0.0
                continue
            r = np.diff(np.log(px))
            z = _z_stat(r)
            signal = 0.0
            if z is not None and z > Z_CRIT:
                signal = float(np.sign(r[-TREND_LOOKBACK:].sum()))
            elif z is not None and z < -Z_CRIT:
                signal = -float(np.sign(r[-REVERSAL_LOOKBACK:].sum()))
            out[t] = float(signal * SCALE)
        return out
