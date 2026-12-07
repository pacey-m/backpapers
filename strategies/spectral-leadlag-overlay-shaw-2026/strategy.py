"""Band-pass cycle slope overlay (equal-weight signal, cap-weight exposure).

Paper: Shaw, L. and Saqr, K. (2026), "Spectral Lead-Lag and Cost-Aware
Allocation in Egyptian Equity Benchmarks". doi:10.66977/xsci.2611.0035

Rules (meta.json "rules"):
1. Each session t, compute daily simple returns z of RSP from adjusted closes
   over the whole available history window (up to about 700 sessions).
2. Design a 2nd-order Butterworth digital band-pass filter, matching
   scipy.signal.butter(2, [fL, fH], btype='band') with fs = 1. Here fL = 1/55
   and fH = 1/25 cycles per session (the paper's cycle T = 40 with a band of
   T +/- 15 sessions). The normalized band edges are Wn = [2/55, 2/25]. This
   gives 5 b and 5 a coefficients.
3. Apply the filter causally (direct-form recursion, as scipy lfilter does,
   with zero initial state) to the RSP return series in chronological order,
   giving the filtered series c.
4. Compute the slope m_t = c_t - c_{t-1} at the latest session.
5. If m_t > 0, set the SPY target weight to 1.0. Otherwise set it to 0.5. The
   rest stays in cash, which earns nothing. RSP always has weight 0.
6. Rebalance daily. The target is executed at the next session's close.

Implementation notes
* scipy is not available, so the filter is designed by hand following scipy's
  steps: analog Butterworth prototype (buttap), prewarping with the internal
  fs = 2, lowpass-to-bandpass transform (lp2bp_zpk), bilinear transform
  (bilinear_zpk) and zpk -> (b, a). The coefficients are computed once at
  import (constants, not state).
* The filter restarts from a zero state on each call over the window passed in
  (lookback = 700 sessions, so up to 699 returns).
* NaN returns (the first one) are dropped. With fewer than 120 returns, or a
  non-finite slope, SPY is held at 0.5. A tie (m == 0) gives 0.5.
* The full target is sent every session (daily rebalance), so SPY is reset to
  exactly 1.0 or 0.5 each day.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "RSP"
TRADED = "SPY"
ORDER = 2
WN = (2.0 / 55.0, 2.0 / 25.0)
MIN_RETURNS = 120
HIGH_WEIGHT = 1.0
LOW_WEIGHT = 0.5


def _butter_bandpass(order: int, wn: tuple[float, float]) -> tuple[np.ndarray, np.ndarray]:
    """Replicates scipy.signal.butter(order, wn, btype='band') (b, a)."""
    # Analog lowpass prototype: poles on the left half of the unit circle, gain 1.
    m = np.arange(-order + 1, order, 2)
    p = -np.exp(1j * math.pi * m / (2 * order))
    k = 1.0
    # Prewarp with the internal fs = 2.
    fs2 = 4.0
    w1 = fs2 * math.tan(math.pi * wn[0] / 2.0)
    w2 = fs2 * math.tan(math.pi * wn[1] / 2.0)
    bw = w2 - w1
    w0 = math.sqrt(w1 * w2)
    # Lowpass -> bandpass.
    p_lp = p * bw / 2.0
    root = np.sqrt(p_lp ** 2 - w0 ** 2 + 0j)
    p_bp = np.concatenate([p_lp + root, p_lp - root])
    z_bp = np.zeros(order, dtype=complex)
    k_bp = k * bw ** order
    # Bilinear transform.
    z_z = (fs2 + z_bp) / (fs2 - z_bp)
    p_z = (fs2 + p_bp) / (fs2 - p_bp)
    z_z = np.concatenate([z_z, -np.ones(len(p_bp) - len(z_bp))])
    k_z = k_bp * float(np.real(np.prod(fs2 - z_bp) / np.prod(fs2 - p_bp)))
    b = np.real(k_z * np.poly(z_z))
    a = np.real(np.poly(p_z))
    return b / a[0], a / a[0]


B_COEF, A_COEF = _butter_bandpass(ORDER, WN)


def _lfilter(b: np.ndarray, a: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Direct-form causal recursion with zero initial state (a[0] == 1)."""
    n_b, n_a = len(b), len(a)
    y = np.zeros(len(x))
    for n in range(len(x)):
        acc = 0.0
        for i in range(n_b):
            if n - i >= 0:
                acc += b[i] * x[n - i]
        for j in range(1, n_a):
            if n - j >= 0:
                acc -= a[j] * y[n - j]
        y[n] = acc
    return y


class Strategy(BaseStrategy):
    universe = ["SPY", "RSP"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        z = prices[SIGNAL].pct_change().dropna().to_numpy(dtype=float)
        if len(z) < MIN_RETURNS or not np.all(np.isfinite(z)):
            return {TRADED: LOW_WEIGHT, SIGNAL: 0.0}
        c = _lfilter(B_COEF, A_COEF, z)
        slope = float(c[-1] - c[-2])
        weight = HIGH_WEIGHT if math.isfinite(slope) and slope > 0.0 else LOW_WEIGHT
        return {TRADED: weight, SIGNAL: 0.0}
