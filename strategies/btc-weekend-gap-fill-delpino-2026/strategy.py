"""BTC CME weekend gap fill.

Paper: Del Pino, M. M. (2026), "What Survives? A Pre-registered Evaluation of
30 Crypto Perpetual-Futures Anomalies for a Small Retail Account, with Costs,
Multiple Testing and Survivorship Controls", SSRN. doi:10.2139/ssrn.7745838

Rules (meta.json "rules"):
1. Data and calls: intraday mode on BTC-USD with 60-minute bars and the UTC
   crypto calendar. The strategy is called every day at the decision times
   04:00, 08:00, 12:00, 16:00, 20:00 and 'close' (24:00 UTC). Each order fills
   one minute later; a 'close' decision fills at the next day's open.
2. Friday reference: the reference level is the BTC-USD close of the Friday
   UTC session, meaning the last bar's close at 24:00 UTC Friday.
3. Entry decision: only at the 'close' decision of each Sunday UTC session.
   Compute gap = Sunday close / Friday reference - 1.
4. If gap >= +1%, go short BTC-USD at weight -1.0. If gap <= -1%, go long at
   weight +1.0. Either way the trade bets on a move back toward the Friday
   reference. If |gap| < 1%, stay flat for that week.
5. Gap-fill exit: at every decision time while in a trade, compare the latest
   60-minute bar close with the Friday reference. A short is closed (weight 0)
   when that close is at or below the reference. A long is closed when that
   close is at or above the reference.
6. Time stop: any trade still open at the 'close' decision of the following
   Wednesday UTC session is closed (weight 0). This is a holding period of
   about three days.
7. No other stop-loss. There is at most one trade per week, and the position
   is 100% of NAV in one direction or flat. When flat, all capital is in
   uninvested cash, which earns nothing.

Implementation notes
* No state is kept between calls. The Friday reference is recomputed from
  ``prices`` each time: it is the close of the last 60-minute bar of the most
  recent Friday UTC session (for a trade entered on Sunday and held Monday to
  Wednesday, that is the Friday before the entry). lookback = 200 hourly bars
  covers Friday 24:00 to Wednesday 24:00 (120 bars) with margin.
* A bar belongs to the session of (bar end time - 1 minute), so the bar ending
  at 24:00 UTC is the last bar of that day whether it is stamped 24:00 of the
  day or 00:00 of the next.
* If the Friday session (or the Sunday session at entry) has no bars in the
  window, no trade is taken that week.
* The current position is read from ctx.holdings. A position found open on
  Thursday, Friday, Saturday or Sunday before the close is past the Wednesday
  time stop and is closed. At the Sunday 'close' decision the new signal
  replaces any position still open (closing it first, per the extraction notes).
* "No change" (None) is returned whenever neither an entry nor an exit fires.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
GAP_THRESHOLD = 0.01
SIZE = 1.0
FRIDAY, SUNDAY, MONDAY, TUESDAY, WEDNESDAY = 4, 6, 0, 1, 2


def _naive_utc(ts: pd.Timestamp) -> pd.Timestamp:
    ts = pd.Timestamp(ts)
    if ts.tzinfo is not None:
        ts = ts.tz_convert("UTC").tz_localize(None)
    return ts


def _session_close(close: pd.Series, day: pd.Timestamp) -> float | None:
    """Close of the last bar of the UTC session ``day`` (None if no bars)."""
    idx = close.index
    if idx.tz is not None:
        idx = idx.tz_convert("UTC").tz_localize(None)
    sessions = (idx - pd.Timedelta(minutes=1)).normalize()
    mask = sessions == day
    if not mask.any():
        return None
    value = float(close[mask].iloc[-1])
    if not pd.notna(value) or value <= 0.0:
        return None
    return value


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    lookback = 200
    decision_times = ["04:00", "08:00", "12:00", "16:00", "20:00", "close"]
    bar = "60Min"
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        close = prices[TICKER].dropna()
        today = _naive_utc(ctx.date).normalize()
        dow = int(today.day_of_week)
        held = float(ctx.holdings.get(TICKER, 0.0))

        # Entry: Sunday 'close' decision.
        if dow == SUNDAY and ctx.is_close:
            target = 0.0
            friday_ref = _session_close(close, today - pd.Timedelta(days=2))
            sunday_close = _session_close(close, today)
            if friday_ref is not None and sunday_close is not None:
                gap = sunday_close / friday_ref - 1.0
                if gap >= GAP_THRESHOLD:
                    target = -SIZE
                elif gap <= -GAP_THRESHOLD:
                    target = SIZE
            if target == held:
                return None
            return {TICKER: target}

        if held == 0.0:
            return None

        # A position outside Monday-Wednesday is past the time stop.
        if dow not in (MONDAY, TUESDAY, WEDNESDAY):
            return {TICKER: 0.0}

        # Gap-fill exit against the most recent Friday's close.
        friday = today - pd.Timedelta(days=(dow - FRIDAY) % 7)
        friday_ref = _session_close(close, friday)
        if friday_ref is not None and len(close) > 0:
            latest = float(close.iloc[-1])
            if held < 0.0 and latest <= friday_ref:
                return {TICKER: 0.0}
            if held > 0.0 and latest >= friday_ref:
                return {TICKER: 0.0}

        # Time stop at Wednesday's close.
        if dow == WEDNESDAY and ctx.is_close:
            return {TICKER: 0.0}
        return None
