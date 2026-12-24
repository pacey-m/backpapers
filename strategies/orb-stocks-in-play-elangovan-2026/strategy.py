"""Opening-range breakout on high-relative-volume names ("stocks in play").

Paper: Elangovan, S. (2026), "The Opening-Range Breakout on Stocks in Play:
The Edge Is Real, the Profits Are Not", Zenodo. doi:10.5281/zenodo.25454711

Rules (meta.json "rules"):
1. Decision times (New York time): 09:35 (entry), every 5 minutes from 09:40
   to 15:55 (stop checks), and 'close-1' (forced exit). Use 5-minute bars.
2. At 09:35, for each instrument, take the first 5-minute bar (09:30-09:35).
   Relative volume = that bar's volume divided by the average volume of the
   same first bar over the previous 14 sessions.
3. Candidates: relative volume >= 1.5 and first bar not flat (close != open).
   Select the top 5 by relative volume.
4. Direction: long if the first bar closed above its open, short if it closed
   below.
5. Stop distance = 10% of the 14-day ATR (daily high-low-close ATR built from
   the intraday bars). Entry price = the fill price.
6. Sizing: each position risks 1% of NAV: weight = 0.01 * entry price / stop
   distance, capped at 0.4 per position. If gross exposure would exceed 2.0,
   scale all weights down proportionally.
7. At each later decision time, close a position if the current bar close has
   crossed its stop (below entry minus stop distance for longs, above entry
   plus stop distance for shorts); otherwise keep it. No new entries after 09:35.
8. At 'close-1' close all positions. Hold nothing overnight.

Implementation notes
* Daily bars are aggregated from the 5-minute bars of each session (high = max,
  low = min, close = last bar's close). The oldest session in the window may be
  cut off by the lookback, so it is always dropped.
* ATR(14) is the simple mean of the true ranges of the 14 sessions before today
  (today excluded, so it is the same at entry and at every stop check). True
  range = max(H-L, |H-prevC|, |L-prevC|). Simple mean rather than Wilder
  smoothing (simplest reading).
* Instruments with fewer than 14 prior sessions of first-bar volume or ATR
  history, or with missing/zero values, are skipped.
* The fill price is not known at the 09:35 decision, so sizing uses the first
  bar's close as the entry price. Stop checks use ctx.entry_price (the actual
  fill price) as the rules say.
* Stops are close-based: checked only on the close of the latest completed
  5-minute bar at each decision time. The stop distance is recomputed from the
  same prior-session ATR at each check, so no state is kept.
* 'close-1' is recognised as the only decision time whose minute is not a
  multiple of 5 (15:59, or 12:59 on early-close days).
* Ties in relative volume are broken alphabetically by ticker.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RVOL_DAYS = 14
ATR_DAYS = 14
RVOL_MIN = 1.5
TOP_N = 5
STOP_ATR_FRAC = 0.10
RISK_PER_TRADE = 0.01
MAX_POSITION = 0.4
MAX_GROSS = 2.0

STOP_TIMES = [
    f"{h:02d}:{m:02d}"
    for h in range(9, 16)
    for m in range(0, 60, 5)
    if (h, m) >= (9, 40) and (h, m) <= (15, 55)
]


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "IWM", "DIA", "XLF", "XLE", "XLK", "XLV", "XLY", "XLI",
        "XLP", "XLU", "XLB", "EEM", "EFA", "TLT", "GLD", "SLV", "USO", "HYG",
        "SMH", "XBI", "KRE", "XOP", "GDX",
    ]
    rebalance = "I"
    decision_times = ["09:35"] + STOP_TIMES + ["close-1"]
    bar = "5Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 1400  # ~17.9 full sessions of 78 bars: 16+ complete prior sessions

    def _prior_daily(self, prices: pd.DataFrame, today: pd.Timestamp):
        day = prices.index.normalize()
        hi = prices["high"].groupby(day).max()
        lo = prices["low"].groupby(day).min()
        cl = prices["close"].groupby(day).last()
        vol_first = prices["volume"].groupby(day).first()
        keep = (hi.index < today)
        keep[0] = False  # oldest session may be truncated by the lookback
        hi, lo, cl, vol_first = hi[keep], lo[keep], cl[keep], vol_first[keep]

        prev = cl.shift(1)
        a = (hi - lo).to_numpy(dtype=float)
        b = (hi - prev).abs().to_numpy(dtype=float)
        c = (lo - prev).abs().to_numpy(dtype=float)
        tr = pd.DataFrame(np.fmax(np.fmax(a, b), c), index=hi.index, columns=hi.columns)
        tr = tr.where(prev.notna()).iloc[1:]
        tail = tr.iloc[-ATR_DAYS:]
        atr = tail.mean().where(tail.count() == ATR_DAYS)

        vtail = vol_first.iloc[-RVOL_DAYS:]
        avg_vol = vtail.mean().where(vtail.count() == RVOL_DAYS)
        return atr, avg_vol

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        t = ctx.time
        if t is None or len(prices) == 0:
            return None

        # Forced exit at close-1 (the only decision whose minute is not a multiple of 5).
        if t.minute % 5 != 0:
            return {} if ctx.holdings else None

        day = prices.index.normalize()
        today = day[-1]
        atr, avg_vol = self._prior_daily(prices, today)

        if t.hour == 9 and t.minute == 35:
            if int((day == today).sum()) != 1:
                return {}
            o = prices["open"].iloc[-1]
            c = prices["close"].iloc[-1]
            v = prices["volume"].iloc[-1]
            cands = []
            for tk in self.universe:
                ot, ct, vt = float(o[tk]), float(c[tk]), float(v[tk])
                av, at = float(avg_vol[tk]), float(atr[tk])
                if not all(np.isfinite([ot, ct, vt, av, at])):
                    continue
                if av <= 0.0 or at <= 0.0 or ct <= 0.0 or ct == ot:
                    continue
                rvol = vt / av
                if rvol >= RVOL_MIN:
                    cands.append((-rvol, tk, 1.0 if ct > ot else -1.0, ct, at))
            cands.sort()
            out: dict[str, float] = {}
            for _, tk, sign, px, at in cands[:TOP_N]:
                stop = STOP_ATR_FRAC * at
                out[tk] = sign * min(RISK_PER_TRADE * px / stop, MAX_POSITION)
            gross = sum(abs(w) for w in out.values())
            if gross > MAX_GROSS:
                out = {tk: w * MAX_GROSS / gross for tk, w in out.items()}
            return {tk: float(w) for tk, w in out.items()}

        # Stop checks.
        last_close = prices["close"].iloc[-1]
        exits: dict[str, float | None] = {}
        for tk, w in ctx.holdings.items():
            entry = ctx.entry_price.get(tk)
            at = float(atr.get(tk, np.nan))
            px = float(last_close.get(tk, np.nan))
            if entry is None or not np.isfinite([entry, at, px]).all() or at <= 0.0:
                continue
            stop = STOP_ATR_FRAC * at
            if (w > 0 and px < entry - stop) or (w < 0 and px > entry + stop):
                exits[tk] = 0.0
        return exits if exits else None
