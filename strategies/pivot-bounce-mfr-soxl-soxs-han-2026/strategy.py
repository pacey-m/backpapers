"""Pivot point bounce with money flow ratio on SOXL/SOXS.

Paper: 韩英善 (2026), "FHAT Technical Note #095: Pivot Point Bounce Strategy:
A Case Study of SOXL and SOXS on December 18, 2026", Zenodo.
doi:10.5281/zenodo.25467175

Rules (meta.json "rules"):
1. Use 15-minute bars of regular-hours data. Decision times: every bar close
   from 10:00 to 15:30 US Eastern. Orders fill one minute later. Always flat at
   the close.
2. At each session start, compute from the prior session's SOXL high H, low L
   and close C: pivot P=(H+L+C)/3, S1=2P-H, R1=2P-L, S2=P-(H-L), R2=P+(H-L).
   Compute the same levels for SOXS from its own prior session.
3. Money flow ratio (MFR) per instrument: typical price = (high+low+close)/3,
   raw flow = typical price*volume. Over the last 14 bars (prior session bars
   included), MFR = sum of raw flow on bars whose typical price rose versus the
   previous bar / sum of raw flow on bars where it fell.
4. Long SOXL entry (support bounce): flat, and the previous 15-minute bar's low
   was at or below SOXL S1 (or S2), and the current bar closes above that level
   and above the previous bar's close, and the SOXL MFR is higher than at the
   previous bar and above 1. Weight +1.0 SOXL.
5. Long SOXS entry (resistance rejection): flat, and the previous bar's SOXL
   high was at or above SOXL R1 (or R2), and the current SOXL bar closes below
   that level and below the previous bar's close, and the SOXL MFR is lower
   than at the previous bar and below 1. Weight +1.0 SOXS. Never hold both; if
   SOXL is held, ignore SOXS signals and vice versa.
6. Exit: close the position when SOXL's price reaches the next pivot level
   above entry (P, or R1 if entered near P) for a SOXL position, or the next
   level below for a SOXS position (measured on SOXL); or when the instrument
   closes 1.0% below the entry price; or at the 15:45 decision (flat before the
   close). No re-entry after 15:30.
7. At most 3 entries per day. Otherwise weights stay 0.

Implementation notes
* All signals (levels, MFR, target) are computed on SOXL, as the extraction
  notes say; SOXS's own pivot levels (rule 2) are therefore not used.
* MFR: when the falling-flow sum is zero the ratio is treated as infinite and
  the MFR condition is skipped (passes) for a SOXL entry; an infinite MFR never
  satisfies the "below 1" SOXS condition.
* "Reaches" the target is checked on the latest completed bar: SOXL's high for
  a SOXL position, SOXL's low for a SOXS position. The stop is close-based: the
  held instrument's latest 15-minute close vs ctx.entry_price. The target is the
  nearest of today's five SOXL levels strictly above (SOXL position) or below
  (SOXS position) SOXL's price at entry; if none exists only the stop and the
  time exit apply. For a SOXS position, SOXL's price at entry is the close of the
  last SOXL bar ending at or before the entry time.
* Decision times are the bar closes 10:00 ... 15:30, the 15:45 flat decision and
  a safety "close-1" decision. On early-close days (13:00) the clock times after
  the close are skipped, entries are possible up to 12:45 and "close-1" (12:59)
  flattens; any decision whose minute is not a multiple of 15 is a flat decision.
* The 3-entries-per-day cap is enforced by replaying today's earlier decisions
  bar by bar (no state is kept between calls); in the replay an entry price is the
  decision bar's close, an approximation of the one-minute-later fill.
* Only sessions with a complete prior session are traded: the window must hold
  at least three sessions so that the prior one is fully inside it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MFR_BARS = 14
WEIGHT = 1.0
STOP = -0.01
MAX_ENTRIES = 3
FIRST_DECISION = 10 * 60        # 10:00
LAST_ENTRY = 15 * 60 + 30       # 15:30
FLAT_TIME = 15 * 60 + 45        # 15:45


def _mfr(high: np.ndarray, low: np.ndarray, close: np.ndarray, volume: np.ndarray) -> np.ndarray:
    """MFR at every bar over the last MFR_BARS typical-price changes (NaN if too short)."""
    tp = (high + low + close) / 3.0
    flow = tp * volume
    change = np.diff(tp)                      # change[k] = tp[k+1] - tp[k]
    pos = np.where(change > 0, flow[1:], 0.0)
    neg = np.where(change < 0, flow[1:], 0.0)
    out = np.full(len(tp), np.nan)
    for i in range(MFR_BARS, len(tp)):
        p = pos[i - MFR_BARS:i].sum()
        n = neg[i - MFR_BARS:i].sum()
        if np.isnan(p) or np.isnan(n):
            continue
        out[i] = np.inf if n == 0 else p / n
    return out


class Strategy(BaseStrategy):
    universe = ["SOXL", "SOXS"]
    rebalance = "I"
    lookback = 80
    decision_times = [
        "10:00", "10:15", "10:30", "10:45", "11:00", "11:15", "11:30", "11:45",
        "12:00", "12:15", "12:30", "12:45", "13:00", "13:15", "13:30", "13:45",
        "14:00", "14:15", "14:30", "14:45", "15:00", "15:15", "15:30", "15:45",
        "close-1",
    ]
    bar = "15Min"
    fields = ["high", "low", "close", "volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = [t for t in self.universe if ctx.holdings.get(t, 0.0) != 0.0]
        now = ctx.time.hour * 60 + ctx.time.minute
        if now >= FLAT_TIME or now % 15 != 0:
            return {} if held else None
        if len(held) > 1:
            return {}

        idx = prices.index
        days = idx.normalize()
        sessions = days.unique()
        if len(sessions) < 3:
            return None
        today, prior = sessions[-1], sessions[-2]
        minutes = idx.hour * 60 + idx.minute

        high = prices["high"]["SOXL"].to_numpy(dtype=float)
        low = prices["low"]["SOXL"].to_numpy(dtype=float)
        close = prices["close"]["SOXL"].to_numpy(dtype=float)
        volume = prices["volume"]["SOXL"].to_numpy(dtype=float)
        closes = {t: prices["close"][t].to_numpy(dtype=float) for t in self.universe}

        pm = np.asarray(days == prior)
        H, L, C = high[pm].max(), low[pm].min(), close[pm][-1]
        P = (H + L + C) / 3.0
        S1, R1 = 2 * P - H, 2 * P - L
        S2, R2 = P - (H - L), P + (H - L)
        levels = [S2, S1, P, R1, R2]
        mfr = _mfr(high, low, close, volume)
        today_idx = np.flatnonzero(np.asarray(days == today))
        first = int(today_idx[0])
        last = len(idx) - 1

        def entry(i: int) -> str | None:
            if i - 1 < first or np.isnan(mfr[i]) or np.isnan(mfr[i - 1]):
                return None
            long_mfr = bool(np.isinf(mfr[i])) or (mfr[i] > mfr[i - 1] and mfr[i] > 1.0)
            short_mfr = (not np.isinf(mfr[i])) and mfr[i] < mfr[i - 1] and mfr[i] < 1.0
            for lvl in (S1, S2):
                if long_mfr and low[i - 1] <= lvl and close[i] > lvl and close[i] > close[i - 1]:
                    return "SOXL"
            for lvl in (R1, R2):
                if short_mfr and high[i - 1] >= lvl and close[i] < lvl and close[i] < close[i - 1]:
                    return "SOXS"
            return None

        def exit_hit(i: int, ticker: str, entry_soxl: float, entry_inst: float) -> bool:
            if entry_inst > 0 and closes[ticker][i] / entry_inst - 1.0 <= STOP:
                return True
            if ticker == "SOXL":
                above = [lv for lv in levels if lv > entry_soxl]
                return bool(above) and high[i] >= min(above)
            below = [lv for lv in levels if lv < entry_soxl]
            return bool(below) and low[i] <= max(below)

        if held:
            tk = held[0]
            entry_inst = float(ctx.entry_price.get(tk, np.nan))
            if tk == "SOXL":
                entry_soxl = entry_inst
            else:
                entered = ctx.entry_date.get(tk)
                k = int(idx.searchsorted(entered, side="right")) - 1 if entered is not None else -1
                entry_soxl = close[k] if k >= 0 else np.nan
            return {} if exit_hit(last, tk, entry_soxl, entry_inst) else None

        if now < FIRST_DECISION or now > LAST_ENTRY:
            return None

        # Replay today's earlier decisions to count entries.
        pos, count, e_soxl, e_inst = None, 0, np.nan, np.nan
        for i in today_idx:
            i = int(i)
            if i >= last:
                break
            if minutes[i] < FIRST_DECISION or minutes[i] > LAST_ENTRY:
                continue
            if pos is not None:
                if exit_hit(i, pos, e_soxl, e_inst):
                    pos = None
            elif count < MAX_ENTRIES:
                sig = entry(i)
                if sig is not None:
                    pos, count = sig, count + 1
                    e_soxl, e_inst = close[i], closes[sig][i]
        if count >= MAX_ENTRIES:
            return None

        sig = entry(last)
        return {sig: WEIGHT} if sig is not None else None
