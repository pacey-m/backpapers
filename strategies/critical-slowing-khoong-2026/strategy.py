"""Critical Slowing: trend-gated return persistence on 30-minute bars.

Paper: Khoong, W. H. (2026), "Novel Physics-Inspired Trading Signals from OHLCV
Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume
Propulsion", arXiv:2612.08094.

Rules (meta.json "rules"):
1. Data: 30-minute regular-session bars (09:30-16:00 ET, 13 bars per day) for
   each of AAPL, AMZN, META, NFLX, NVDA and TSLA. Each stock is an independent
   sleeve with a fixed weight of 1/6 of NAV when long and 0 when flat. The
   remaining capital is held in cash.
2. Decision times: at the end of every 30-minute bar, i.e. 10:00, 10:30, ...,
   15:30 and 'close' (16:00). Orders fill one minute later; a decision at the
   close fills at the next day's open.
3. Let C_t be the close of the most recent completed bar, x_t = ln(C_t) and
   r_t = x_t - x_{t-1} (consecutive bars, including the overnight step from the
   last bar of one day to the first bar of the next). Set N = 40 and
   q = max(2, floor(N/4)) = 10.
4. Persistence A_t: over the N pairs (r_u, r_{u-1}) for u = t-N+1..t,
   A_t = sample covariance(r_u, r_{u-1}) / sample variance(r_{u-1}), using
   ddof=1 for both. Its change is dA_t = A_t - A_{t-q}.
5. Volatility ratio R_t: the sample variance of the N returns r_{t-N+1..t}
   (including the current return), divided by the sample variance of the
   3N = 120 returns r_{t-120..t-1} (ending at the previous bar).
6. Trend m_t = (x_t - x_{t-N}) / (sd(r_{t-N}, ..., r_{t-1}) * sqrt(N)), using
   the sample standard deviation.
7. Up bar: U_t = 1 if C_t > C_{t-1}, else 0.
8. Entry (when flat): go long the sleeve (weight 1/6) if A_t >= 0, dA_t > 0,
   R_t >= 1, m_t >= 0.25 and U_t = 1. If any feature is undefined
   (insufficient history or zero variance), do not enter.
9. Exit (when long): set the weight to 0 if any of these holds: m_t <= 0;
   A_t < -0.05; R_t < 0.8; U_t = 0; the position has been held 120 bars (3N)
   or more since its entry fill; or the stop-loss is hit, i.e.
   C_t / entry price - 1 <= -0.10.
10. After an exit the sleeve is flat and may re-enter at a later decision when
    the entry conditions hold again. Otherwise the existing state is left
    unchanged (no change).

Implementation notes
* bar = "30Min"; the window holds only bars completed by the decision time, so
  the last row is the bar that just ended (at "close", the session's last bar,
  also on early-close days, where later clock-time decisions are skipped).
* Returns are taken on the concatenated bar series, overnight steps included.
  The features need 122 closes (x_{t-121}..x_t); with fewer, no entry.
* Undefined features (zero variance, too little history) are NaN. A NaN
  feature never triggers an entry and never triggers an exit by itself; the
  up-bar test, the stop and the maximum hold still apply to a held position.
* Bars held = ctx.sessions_held (completed bars since the entry fill); exit
  at >= 120. lookback = 200 bars > 120, so the count is never truncated.
* The stop is close-based: checked on completed bar closes only.
* Sleeves with no action return None (kept as is); if no sleeve acts, the
  whole decision returns None.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N = 40
Q = max(2, N // 4)          # 10
LONG_WIN = 3 * N            # 120
SLEEVE = 1.0 / 6.0
A_MIN = 0.0
M_MIN = 0.25
R_MIN = 1.0
A_EXIT = -0.05
R_EXIT = 0.8
MAX_HOLD = 3 * N            # 120 bars
STOP = -0.10
MIN_CLOSES = LONG_WIN + 2   # 122 closes -> 121 returns


def _persistence(r: np.ndarray, end: int) -> float:
    """A over the N pairs (r_u, r_{u-1}) with u ending at index ``end``."""
    if end - N < 0:
        return math.nan
    y = r[end - N + 1:end + 1]
    z = r[end - N:end]
    var_z = float(np.var(z, ddof=1))
    if not var_z > 0.0:
        return math.nan
    cov = float(np.sum((y - y.mean()) * (z - z.mean()))) / (N - 1)
    return cov / var_z


def _features(close: np.ndarray) -> tuple[float, float, float, float, bool]:
    """Return (A_t, dA_t, R_t, m_t, up_bar) for one ticker's closes."""
    up = bool(len(close) >= 2 and close[-1] > close[-2])
    if len(close) < MIN_CLOSES or np.any(close <= 0.0):
        return math.nan, math.nan, math.nan, math.nan, up
    x = np.log(close)
    r = np.diff(x)
    n = len(r)
    a_now = _persistence(r, n - 1)
    a_prev = _persistence(r, n - 1 - Q)
    d_a = a_now - a_prev
    short_var = float(np.var(r[n - N:], ddof=1))
    long_var = float(np.var(r[n - 1 - LONG_WIN:n - 1], ddof=1))
    ratio = short_var / long_var if long_var > 0.0 else math.nan
    sd = float(np.std(r[n - 1 - N:n - 1], ddof=1))
    trend = (x[-1] - x[-1 - N]) / (sd * math.sqrt(N)) if sd > 0.0 else math.nan
    return a_now, d_a, ratio, trend, up


class Strategy(BaseStrategy):
    universe = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "TSLA"]
    rebalance = "I"
    decision_times = [
        "10:00", "10:30", "11:00", "11:30", "12:00", "12:30",
        "13:00", "13:30", "14:00", "14:30", "15:00", "15:30", "close",
    ]
    bar = "30Min"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        for tk in self.universe:
            if tk not in prices.columns:
                out[tk] = None
                continue
            close = prices[tk].dropna().to_numpy(dtype=float)
            if len(close) < 2:
                out[tk] = None
                continue
            a_now, d_a, ratio, trend, up = _features(close)
            held = ctx.holdings.get(tk, 0.0) > 0.0
            if held:
                entry_px = ctx.entry_price.get(tk)
                stop_hit = (
                    entry_px is not None and entry_px > 0.0
                    and close[-1] / entry_px - 1.0 <= STOP
                )
                exit_now = (
                    trend <= 0.0
                    or a_now < A_EXIT
                    or ratio < R_EXIT
                    or not up
                    or ctx.sessions_held(tk, prices) >= MAX_HOLD
                    or stop_hit
                )
                out[tk] = 0.0 if exit_now else None
            else:
                enter = (
                    up
                    and a_now >= A_MIN
                    and d_a > 0.0
                    and ratio >= R_MIN
                    and trend >= M_MIN
                )
                out[tk] = SLEEVE if enter else None
        if all(v is None for v in out.values()):
            return None
        return out
