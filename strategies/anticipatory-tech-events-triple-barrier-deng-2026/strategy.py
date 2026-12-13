"""Anticipatory oversold events with triple-barrier exits (primary stage only).

Paper: Deng, Y. (2026), "Can AI Reduce Risk in Anticipatory Medium-Term
Quantitative Trading?", arXiv:2612.08107.

Rules (meta.json "rules"):
1. Universe: the 26 ETFs listed. Decisions are made daily on closes; trades
   fill at the next session's close.
2. Indicators per ETF, from daily adjusted closes C. RSI(14) is
   100 - 100/(1+RS), where RS is the sum of up-moves over the last 14 sessions
   divided by the sum of down-moves over the same 14 sessions (simple sums, as
   in the paper). If the sum of down-moves is 0, RSI = 100.
3. Bollinger bands: middle band MB = 20-session simple mean of C; sigma_BB =
   population standard deviation of the same 20 closes; lower band
   LB = MB - 2*sigma_BB.
4. MACD: MACD = EWMA12(C) - EWMA26(C) and Signal = EWMA9(MACD), each with
   alpha = 2/(N+1), recursive (pandas ewm span=N, adjust=False) over the
   available history. Hist = MACD - Signal and dHist_t = Hist_t - Hist_{t-1}.
5. Long entry event on day t if ANY of the following holds.
   (a) RSI_{t-1} >= 30 and RSI_t < 30. (b) C_{t-1} >= LB_{t-1} and C_t < LB_t.
   (c) MACD_t < 0, Hist_t < 0, dHist_{t-1} <= 0 and dHist_t > 0.
6. Volatility target at the signal date: sigma = exponentially weighted
   standard deviation (span 60) of daily simple returns over the last 60
   sessions up to the signal date.
7. Position sizing: at most 10 concurrent positions, each at a fixed weight of
   0.10 of NAV. On a signal day, ETFs that already hold a position ignore new
   events. If more ETFs signal than there are free slots, fill the slots in
   order of lowest current RSI. The rest of the capital stays in cash.
8. Exit (triple barrier), checked daily on closes for each open position.
   Close if C_t >= entry_price*(1+3*sigma) (profit target), if
   C_t <= entry_price*(1-3*sigma) (stop-loss), or if 20 sessions have passed
   since the entry date (vertical barrier). sigma is the value computed at the
   signal date, i.e. the session before the entry fill.
9. After an exit, the ETF may be re-entered on any later new event. No short
   positions are taken.

Implementation notes
* Open positions come from ctx.holdings / ctx.entry_date / ctx.entry_price; no
  state is stored. sigma for a held position is recomputed from the window at
  the session just before the entry (fill) date.
* Barriers are close-based: they are checked on daily closes only and the exit
  fills at the next session's close.
* The holding period counts sessions after the entry (fill) session
  (ctx.sessions_held); the position is closed once it reaches 20.
* Slots freed by exits decided today are available to entries decided today
  (both fill at the same next close).
* Kept positions are returned as None, so they drift and are never re-sized
  to 0.10. Days with no entry and no exit return None (no trade).
* "Available history" for the recursive MACD EWMAs is the lookback window
  (300 sessions), long enough for the recursions to have converged.
* Indicators are used only for ETFs with at least 60 priced sessions; ETFs
  with no price on the decision date are skipped. If sigma cannot be computed
  for a held position, only the vertical barrier applies. RSI ties are broken
  by ticker.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_N = 14
RSI_LEVEL = 30.0
BB_N = 20
BB_K = 2.0
MACD_FAST, MACD_SLOW, MACD_SIGNAL = 12, 26, 9
VOL_SPAN = 60
VOL_WINDOW = 60
BARRIER_K = 3.0
MAX_HOLD = 20
MAX_POSITIONS = 10
SLOT_WEIGHT = 0.10
MIN_HISTORY = 60


def _rsi(prices: pd.DataFrame) -> pd.DataFrame:
    delta = prices.diff()
    up = delta.clip(lower=0.0).rolling(RSI_N).sum()
    down = (-delta).clip(lower=0.0).rolling(RSI_N).sum()
    safe_down = down.where(down > 0.0)
    rsi = 100.0 - 100.0 / (1.0 + up / safe_down)
    return rsi.where(~((down == 0.0) & up.notna()), 100.0)


def _sigma_at(close: pd.Series, pos: int) -> float:
    """EWM std (span 60) of the last 60 daily returns ending at row ``pos``."""
    if pos < 1:
        return float("nan")
    rets = close.iloc[: pos + 1].pct_change().iloc[1:].dropna().iloc[-VOL_WINDOW:]
    if len(rets) < 2:
        return float("nan")
    return float(rets.ewm(span=VOL_SPAN).std().iloc[-1])


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "IWM", "VTI",
        "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY",
        "IAI", "IBB", "IGV", "IHI", "IYT", "IYZ", "KBE", "KIE", "PBJ", "PEJ", "XRT",
        "GLD",
    ]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        last = prices.iloc[-1]
        orders: dict[str, float | None] = {}

        # --- exits (triple barrier) ---
        held = [t for t, w in ctx.holdings.items() if t in self.universe and w != 0.0]
        n_open = 0
        for t in held:
            close_t = last.get(t)
            if close_t is None or not np.isfinite(close_t):
                orders[t] = None
                n_open += 1
                continue
            exit_now = ctx.sessions_held(t, prices) >= MAX_HOLD
            entered = ctx.entry_date.get(t)
            entry_px = ctx.entry_price.get(t)
            if not exit_now and entered is not None and entry_px is not None:
                pos = int(prices.index.searchsorted(entered))
                if pos < len(prices.index) and prices.index[pos] == entered:
                    sigma = _sigma_at(prices[t], pos - 1)
                    if np.isfinite(sigma) and sigma > 0.0:
                        if close_t >= entry_px * (1.0 + BARRIER_K * sigma):
                            exit_now = True
                        elif close_t <= entry_px * (1.0 - BARRIER_K * sigma):
                            exit_now = True
            if exit_now:
                orders[t] = 0.0
            else:
                orders[t] = None
                n_open += 1
        n_exits = sum(1 for v in orders.values() if v == 0.0)

        # --- entries ---
        free = MAX_POSITIONS - n_open
        n_entries = 0
        if free > 0 and len(prices) >= 2:
            rsi = _rsi(prices)
            mb = prices.rolling(BB_N).mean()
            lb = mb - BB_K * prices.rolling(BB_N).std(ddof=0)
            macd = (prices.ewm(span=MACD_FAST, adjust=False).mean()
                    - prices.ewm(span=MACD_SLOW, adjust=False).mean())
            hist = macd - macd.ewm(span=MACD_SIGNAL, adjust=False).mean()
            dhist = hist.diff()
            counts = prices.notna().sum()

            candidates: list[tuple[float, str]] = []
            for t in self.universe:
                if t in held or t not in prices.columns:
                    continue
                c0, c1 = last[t], prices[t].iloc[-2]
                if not np.isfinite(c0) or counts[t] < MIN_HISTORY:
                    continue
                r0, r1 = rsi[t].iloc[-1], rsi[t].iloc[-2]
                ev_rsi = bool(r1 >= RSI_LEVEL and r0 < RSI_LEVEL)
                ev_bb = bool(c1 >= lb[t].iloc[-2] and c0 < lb[t].iloc[-1])
                ev_macd = bool(macd[t].iloc[-1] < 0.0 and hist[t].iloc[-1] < 0.0
                               and dhist[t].iloc[-2] <= 0.0 and dhist[t].iloc[-1] > 0.0)
                if (ev_rsi or ev_bb or ev_macd) and np.isfinite(r0):
                    candidates.append((float(r0), t))
            candidates.sort()
            for _, t in candidates[:free]:
                orders[t] = SLOT_WEIGHT
                n_entries += 1

        if n_exits == 0 and n_entries == 0:
            return None
        return orders
