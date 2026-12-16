"""Opening range breakout with a compression gate and a relative-volume filter.

Paper: Hashimoto, K. (2026), "SMT Formal Verification of Quantitative Execution
Invariants and the Friday Afternoon Cross-Asset Exit Divergence: Microsoft Z3
Theorem Proving, Opening Range Compression Gates, and Pre-Weekend Equity vs.
Safe-Haven Gold Asymmetry", SSRN. doi:10.2139/ssrn.7684999

Rules (meta.json "rules"):
1. Use 5-minute bars of the 12 ETFs. Decision times are 10:00, 10:30, 11:00,
   11:30, 12:00, 12:30 and 13:00 ET, plus 'close-1' for the exit. Orders fill
   one minute later.
2. Opening range for each ETF: the high and low of the 09:30-10:00 bars.
   ORB% = (OR high - OR low) / the 09:30 open.
3. Gate: at 10:00, compute the cross-sectional median ORB% over the 12 ETFs.
   If it is 0.75% or higher, take no trades that day.
4. Relative volume: RVOL_open = the ETF's total volume in 09:30-10:00 today
   divided by the average of the same window over the previous 20 sessions.
   Only ETFs with RVOL_open >= 1.5 are eligible.
5. Entry: at each decision time from 10:00 to 13:00, for an eligible ETF that
   is flat and has not yet traded today, go long if the last completed bar's
   close is above the OR high, or short if it is below the OR low. Take at most
   one entry per ETF per day, and never re-enter after an exit.
6. Sizing: each position has weight +1/12 (long) or -1/12 (short) of NAV.
   Gross exposure is therefore at most 1 and the rest stays in cash.
7. Exit: close every position at the 'close-1' decision time (the order fills
   at the close). Hold nothing overnight. There is no stop-loss.
8. The strategy is expected to be in the market only on days that pass the gate
   and have at least one volume-eligible breakout; it is flat on many days.

Implementation notes
* Bars are indexed by their END time, so the 09:30-10:00 opening range is the
  six bars ending 09:35 ... 10:00 (start times 09:30-09:55). The bar ending
  10:00 is complete at the 10:00 decision. The "09:30 open" is the open of the
  bar ending 09:35.
* An ETF is skipped for the day if any of its six opening bars is missing
  today, or if any of the previous 20 sessions lacks a complete opening window.
  The gate median is taken over the ETFs with a complete opening range today.
* The gate uses only opening-range bars, so recomputing it at every decision
  gives the same answer as evaluating it once at 10:00.
* Positions are only closed at close-1, so an ETF that is flat at an entry
  decision has not traded yet today: "flat" implements both "not yet traded
  today" and "never re-enter". Held positions are returned as None (kept).
* Any decision that is not one of the seven entry times is the close-1 exit
  (12:59 on early-close days, when the 13:00 decision is skipped).
* lookback = 1800 five-minute bars (about 23 sessions) so the window holds the
  20 previous sessions' complete opening windows plus today.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_TIMES = {"10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00"}
OR_FIRST_END = 9 * 60 + 35   # end time of the 09:30-09:35 bar, minutes
OR_LAST_END = 10 * 60        # end time of the 09:55-10:00 bar, minutes
OR_BARS = 6
GATE = 0.0075
RVOL_MIN = 1.5
RVOL_SESSIONS = 20
SIZE = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "DIA", "XLF", "XLE",
                "XLK", "XLV", "XLY", "XLI", "EEM", "GLD"]
    rebalance = "I"
    decision_times = ["10:00", "10:30", "11:00", "11:30", "12:00", "12:30",
                      "13:00", "close-1"]
    bar = "5Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 1800

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if ctx.time is None or len(prices) == 0:
            return None
        held = {t for t, w in ctx.holdings.items() if w != 0}
        hhmm = f"{ctx.time.hour:02d}:{ctx.time.minute:02d}"
        if hhmm not in ENTRY_TIMES:
            return {} if held else None  # close-1 exit: flat overnight

        idx = prices.index
        days = idx.normalize()
        today = days[-1]
        if today != ctx.time.normalize():
            return None
        minutes = np.asarray(idx.hour) * 60 + np.asarray(idx.minute)
        or_mask = (minutes >= OR_FIRST_END) & (minutes <= OR_LAST_END)
        or_days = days[or_mask]

        complete = None
        for f in ["open", "high", "low", "close", "volume"]:
            ok = prices[f][or_mask].groupby(or_days).count() == OR_BARS
            complete = ok if complete is None else (complete & ok)
        if complete is None or today not in complete.index:
            return None
        or_high = prices["high"][or_mask].groupby(or_days).max()
        or_low = prices["low"][or_mask].groupby(or_days).min()
        or_open = prices["open"][or_mask].groupby(or_days).first()
        or_vol = prices["volume"][or_mask].groupby(or_days).sum()

        # Gate: cross-sectional median ORB% over ETFs with a complete opening range.
        valid = [t for t in self.universe
                 if bool(complete.loc[today, t]) and float(or_open.loc[today, t]) > 0.0]
        if not valid:
            return None
        orb = [(float(or_high.loc[today, t]) - float(or_low.loc[today, t]))
               / float(or_open.loc[today, t]) for t in valid]
        if float(np.median(orb)) >= GATE:
            return None

        prior_days = complete.index[complete.index < today][-RVOL_SESSIONS:]
        if len(prior_days) < RVOL_SESSIONS:
            return None
        today_close = prices["close"][days == today]

        out: dict[str, float | None] = {t: None for t in held}
        new_entry = False
        for t in valid:
            if t in held:
                continue
            if not bool(complete.loc[prior_days, t].all()):
                continue
            avg_vol = float(or_vol.loc[prior_days, t].mean())
            if not avg_vol > 0.0:
                continue
            if float(or_vol.loc[today, t]) / avg_vol < RVOL_MIN:
                continue
            last = float(today_close[t].iloc[-1])
            if not np.isfinite(last):
                continue
            if last > float(or_high.loc[today, t]):
                out[t] = SIZE
                new_entry = True
            elif last < float(or_low.loc[today, t]):
                out[t] = -SIZE
                new_entry = True
        return out if new_entry else None
