"""Time-series momentum plus Turtle breakouts with a volatility-dormancy filter.

Paper: Krol, O. (2026), "Steretic Logic as a Risk Filter for Trend-Following
Trading Systems: Gains over Classical Rules and Limits of the Theory", Zenodo.
doi:10.5281/zenodo.24969583

Rules (meta.json "rules"):
1. Universe: SPY, GLD, USO. The decision runs every session using adjusted
   daily closes.
2. Volatility proxy N(k) for each instrument: the simple average of the
   absolute close-to-close price change (in price units) over the last k
   sessions, including today. Use N20 = N(20) and N100 = N(100). This replaces
   the paper's true-range ATR, because only closes are available.
3. Sizing: each position risks 1% of NAV against a stop at 2*N20, so its
   absolute weight is 0.01 * close / (2 * N20) = 0.005 * close / N20, using the
   close and N20 on the date the weight is set.
4. Momentum sleeve: on the last session of each month (and on the first
   decision date), for each instrument compare today's close with the close 252
   sessions earlier. If today's close is higher, the momentum weight is
   +0.005 * close / N20; otherwise it is -0.005 * close / N20. Hold this weight
   unchanged until the next month-end.
5. Breakout sleeve, entry: when the instrument has no open breakout position,
   check two conditions. A long signal is today's close above the highest close
   of the previous 55 sessions (today excluded); a short signal is today's close
   below the lowest close of the previous 55 sessions. The dormancy filter
   requires today's N20 / N100 to be at most 0.8. If a signal occurs and the
   filter holds, open the position with weight +/-0.005 * close / N20. Record
   the entry price (today's close) and the entry N20.
6. Breakout sleeve, exit: close a long breakout when today's close is below the
   lowest close of the previous 20 sessions, or when today's close is at or
   below entry price - 2 * entry N20. Close a short breakout when today's close
   is above the highest close of the previous 20 sessions, or when today's
   close is at or above entry price + 2 * entry N20. While the position is
   open, its weight stays at the entry weight. A new entry in the same
   instrument may occur from the next session onward.
7. The target weight of each instrument is the momentum weight plus the
   breakout weight. The two sleeves may offset each other.
8. If the sum of absolute target weights exceeds 2, scale all weights down
   proportionally so that it equals 2. Any capital not invested stays in cash,
   which earns nothing.
9. Return 'no change' only when no instrument's target weight changed since
   the previous session.

Implementation notes
* No state is kept between calls. Both sleeves are rebuilt on every call by
  replaying the deterministic rules over the whole price window (lookback 700
  sessions). The breakout replay starts flat at the first row where the 55-day
  extreme and N100 exist, so a breakout that opened before the window would be
  missed; with ~600 replayed sessions this practically never matters.
* Month-ends inside the window are rows whose next row falls in another
  calendar month; the decision date itself is a month-end when
  ctx.is_month_end. The momentum weight in force is the one computed at the
  most recent month-end row (0 if that row lacks 253 closes or N20 <= 0).
* "First decision date": detected as a decision with no holdings, where the
  momentum weight is computed from today's close. On the few sessions between
  that first decision and the first month-end, the replay cannot know the first
  decision date, so it uses the most recent month-end in the window instead
  (a simplification).
* Exits and stops are close-based (checked on daily closes); an exit on a
  session blocks a new entry in that instrument on the same session.
* Rule 9: the targets for today and for the previous session are both computed
  in this call; if none changed (and something is already held), return None.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_SHORT = 20
N_LONG = 100
MOM_SESSIONS = 252
BREAKOUT_ENTRY = 55
BREAKOUT_EXIT = 20
DORMANCY_MAX = 0.8
RISK_FACTOR = 0.005  # 0.01 / 2
STOP_N = 2.0
MAX_GROSS = 2.0
TOL = 1e-12


def _size(close: float, n20: float) -> float:
    if not np.isfinite(n20) or n20 <= 0.0 or not np.isfinite(close):
        return 0.0
    return RISK_FACTOR * close / n20


def _breakout_path(close: pd.Series) -> np.ndarray:
    """Replay the breakout sleeve; returns its weight on every row."""
    absdiff = close.diff().abs()
    n20 = absdiff.rolling(N_SHORT).mean().to_numpy(dtype=float)
    n100 = absdiff.rolling(N_LONG).mean().to_numpy(dtype=float)
    prev = close.shift(1)
    hi55 = prev.rolling(BREAKOUT_ENTRY).max().to_numpy(dtype=float)
    lo55 = prev.rolling(BREAKOUT_ENTRY).min().to_numpy(dtype=float)
    hi20 = prev.rolling(BREAKOUT_EXIT).max().to_numpy(dtype=float)
    lo20 = prev.rolling(BREAKOUT_EXIT).min().to_numpy(dtype=float)
    c = close.to_numpy(dtype=float)

    out = np.zeros(len(c))
    pos, entry_p, entry_n, wt = 0, 0.0, 0.0, 0.0
    for i in range(len(c)):
        exited = False
        if pos > 0 and (c[i] < lo20[i] or c[i] <= entry_p - STOP_N * entry_n):
            pos, wt, exited = 0, 0.0, True
        elif pos < 0 and (c[i] > hi20[i] or c[i] >= entry_p + STOP_N * entry_n):
            pos, wt, exited = 0, 0.0, True
        if pos == 0 and not exited:
            valid = (
                np.isfinite(hi55[i]) and np.isfinite(lo55[i])
                and np.isfinite(n20[i]) and np.isfinite(n100[i])
                and n20[i] > 0.0 and n100[i] > 0.0
            )
            if valid and n20[i] / n100[i] <= DORMANCY_MAX:
                if c[i] > hi55[i]:
                    pos = 1
                elif c[i] < lo55[i]:
                    pos = -1
                if pos != 0:
                    entry_p, entry_n = c[i], n20[i]
                    wt = pos * _size(c[i], n20[i])
                    if wt == 0.0:
                        pos = 0
        out[i] = wt
    return out


def _momentum_at(close: np.ndarray, n20: np.ndarray, i: int) -> float:
    if i < 0 or i < MOM_SESSIONS:
        return 0.0
    size = _size(close[i], n20[i])
    return size if close[i] > close[i - MOM_SESSIONS] else -size


def _cap(w: dict[str, float]) -> dict[str, float]:
    gross = sum(abs(v) for v in w.values())
    if gross > MAX_GROSS:
        return {t: v * MAX_GROSS / gross for t, v in w.items()}
    return w


class Strategy(BaseStrategy):
    universe = ["SPY", "GLD", "USO"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        n = len(prices)
        last = n - 1
        first_decision = len(ctx.holdings) == 0

        periods = prices.index.to_period("M")
        month_end = np.zeros(n, dtype=bool)
        if n > 1:
            month_end[:-1] = np.asarray(periods[:-1] != periods[1:])
        month_end[last] = bool(ctx.is_month_end)

        def last_month_end(i: int) -> int:
            idx = np.flatnonzero(month_end[: i + 1])
            return int(idx[-1]) if len(idx) else -1

        me_today = last if first_decision else last_month_end(last)
        me_prev = last_month_end(last - 1) if n > 1 else -1

        today: dict[str, float] = {}
        prev: dict[str, float] = {}
        for t in self.universe:
            close = prices[t].astype(float)
            c = close.to_numpy(dtype=float)
            n20 = close.diff().abs().rolling(N_SHORT).mean().to_numpy(dtype=float)
            brk = _breakout_path(close)
            today[t] = float(_momentum_at(c, n20, me_today) + brk[last])
            prev[t] = float(_momentum_at(c, n20, me_prev) + (brk[last - 1] if n > 1 else 0.0))

        today = _cap(today)
        prev = _cap(prev)

        if not first_decision and all(abs(today[t] - prev[t]) <= TOL for t in self.universe):
            return None
        return {t: float(v) for t, v in today.items()}
