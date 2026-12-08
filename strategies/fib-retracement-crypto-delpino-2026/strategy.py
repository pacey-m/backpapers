"""Fibonacci 61.8% retracement pullback entries on BTC and ETH.

Paper: Del Pino, M. M. (2026), "What Survives? A Pre-registered Evaluation of
30 Crypto Perpetual-Futures Anomalies for a Small Retail Account, with Costs,
Multiple Testing and Survivorship Controls", SSRN Working Paper.
doi:10.2139/ssrn.7745838

Rules (meta.json "rules"):
1. Universe and sizing: BTC-USD and ETH-USD. Each coin is handled independently
   and has its own slot of 50% of NAV. A position in a coin is either +0.5
   (long), -0.5 (short) or 0. Unused capital stays in cash and earns nothing.
2. The strategy is evaluated every daily session (UTC calendar day). Signals
   use daily closes only.
3. Swing definition: on decision day t, look at the 45 daily closes ending at
   the previous day t-1 (days t-45 to t-1). Let H be the highest close in that
   window and L the lowest close, with their dates tH and tL.
4. Minimum swing size: a swing counts only if (H - L) / L >= 0.20.
5. Up-swing: if tL is earlier than tH, the swing is up. The long trigger level
   is F = H - 0.618 * (H - L).
6. Long entry: if the coin has no open position, the previous close C(t-1) was
   above F, today's close C(t) is at or below F, and C(t) is still above L,
   go long 0.5 NAV.
7. Down-swing: if tH is earlier than tL, the swing is down. The short trigger
   level is F = L + 0.618 * (H - L).
8. Short entry: if the coin has no open position, C(t-1) was below F, C(t) is
   at or above F, and C(t) is still below H, go short 0.5 NAV.
9. Frozen levels: at entry, record H and L for the trade. They stay fixed for
   the life of the trade.
10. Long exits, checked on each later daily close: profit target if the close
    is at or above the recorded H; stop-loss if the close is at or below the
    recorded L; time exit after 20 sessions since entry. Then go flat.
11. Short exits: profit target if the close is at or below the recorded L;
    stop-loss if the close is at or above the recorded H; time exit after 20
    sessions. Then go flat.
12. Re-entry: after an exit, a new entry is allowed from the next decision day,
    using the same trigger rules on a freshly computed swing.
13. On days with no entry or exit, return 'no change'. Gross exposure never
    exceeds 1.0.

Implementation notes
* No state is kept on self. The frozen H and L of an open trade are rebuilt
  from the price window: ctx.entry_date is the session the entry filled (one
  session after the entry decision), so the decision day is the row before it
  and the swing window is the 45 closes before that decision day. That gives
  exactly the H and L seen at entry.
* Time exit: the position is closed when ctx.sessions_held (daily sessions
  since the entry fill) reaches 20. If the entry session is no longer in the
  window, sessions_held equals len(prices) >= 20, so the time exit fires.
  If the frozen levels cannot be rebuilt for any other reason, the coin is
  closed (cannot happen with lookback = 70).
* Stops and targets are close-based: checked on daily closes only.
* Exits are checked before entries; a coin that exits today does not re-enter
  the same day. tH/tL ties take the first occurrence; tH == tL or a window with
  missing data means no entry.
* When some coin enters or exits, the other coin gets None (kept untouched);
  when nothing fires, the method returns None.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SLOT = 0.5
SWING_WINDOW = 45
MIN_SWING = 0.20
FIB = 0.618
MAX_HOLD = 20


def _swing(window: pd.Series) -> tuple[float, float, int, int] | None:
    """H, L and their positions in the window, or None if unusable."""
    if len(window) != SWING_WINDOW or window.isna().any():
        return None
    values = window.to_numpy(dtype=float)
    i_h = int(values.argmax())
    i_l = int(values.argmin())
    h, l = float(values[i_h]), float(values[i_l])
    if not (math.isfinite(h) and math.isfinite(l)) or l <= 0.0 or h <= l:
        return None
    return h, l, i_h, i_l


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 70

    def _exit(self, col: pd.Series, held: float, ticker: str,
              prices: pd.DataFrame, ctx: Context) -> bool:
        if ctx.sessions_held(ticker, prices) >= MAX_HOLD:
            return True
        entered = ctx.entry_date.get(ticker)
        if entered is None:
            return True
        pos = int((prices.index < entered).sum())
        if pos >= len(prices) or prices.index[pos] != entered:
            return True
        decision = pos - 1  # entry decision day
        start = decision - SWING_WINDOW
        if start < 0:
            return True
        swing = _swing(col.iloc[start:decision])
        if swing is None:
            return True
        h, l, _, _ = swing
        close = float(col.iloc[-1])
        if held > 0:
            return close >= h or close <= l
        return close <= l or close >= h

    def _entry(self, col: pd.Series) -> float:
        if len(col) < SWING_WINDOW + 1:
            return 0.0
        swing = _swing(col.iloc[-SWING_WINDOW - 1:-1])
        if swing is None:
            return 0.0
        h, l, i_h, i_l = swing
        if (h - l) / l < MIN_SWING or i_h == i_l:
            return 0.0
        prev, close = float(col.iloc[-2]), float(col.iloc[-1])
        if not (math.isfinite(prev) and math.isfinite(close)):
            return 0.0
        if i_l < i_h:  # up-swing
            f = h - FIB * (h - l)
            if prev > f and close <= f and close > l:
                return SLOT
        else:  # down-swing
            f = l + FIB * (h - l)
            if prev < f and close >= f and close < h:
                return -SLOT
        return 0.0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for ticker in self.universe:
            col = prices[ticker]
            held = float(ctx.holdings.get(ticker, 0.0))
            if held != 0.0:
                if self._exit(col, held, ticker, prices, ctx):
                    out[ticker] = 0.0
                    changed = True
                else:
                    out[ticker] = None
            else:
                w = self._entry(col)
                if w != 0.0:
                    out[ticker] = float(w)
                    changed = True
                else:
                    out[ticker] = None
        return out if changed else None
