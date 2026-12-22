"""Shipping asset-play: buy rock-bottom, sell peak.

Paper: Goulielmos, A. M. (2020), "The Investment Strategy and the Growth Policy
of Greek Shipowners Revealed, 1946-2020", Modern Economy 11, 1858-1886.
doi:10.4236/me.2020.1111125

Rules (meta.json "rules"):
1. Universe: SBLK, GNK, DAC, FRO, DHT, STNG, TNK. Each stock has a maximum
   weight of 1/7 (about 14.3% of NAV). Idle capital stays in cash.
2. Each session, for each stock, compute the ratio r = today's adjusted close
   divided by the simple mean of its last 650 daily closes. Use the available
   history if it is shorter, but require at least 400 sessions.
3. Entry: if a stock is not held and r <= 0.72 (price at least 28% below its
   long-run average), go long with a weight of 1/7.
4. Exit: if a stock is held and r >= 1.30 (price well above its long-run
   average), or it has been held for more than 750 sessions, set its weight to 0.
5. On all other days keep existing positions unchanged (no change). No shorting.
   Total gross exposure is therefore at most 1.
6. The strategy is expected to be mostly in cash or only partly invested,
   because entries require deep discounts.

Implementation notes
* The current position comes from ctx.holdings (held = positive weight).
* r uses the non-NaN closes in the 650-row window, today's close included.
  A stock with fewer than 400 closes gets no ratio signal (no entry, no
  ratio exit); the holding-period exit still applies to it.
* Holding period: the window holds only 650 sessions, fewer than 750. While the
  entry session lies inside the window, sessions held is exact
  (ctx.sessions_held). When it lies before the window, the sessions between
  the entry and the window start are approximated by the weekday count
  (np.busday_count), which ignores exchange holidays, so the 750-session exit
  may fire a few sessions early.
* Tickers without an entry or exit signal get None (kept untouched); if no
  ticker changes, the method returns None (no trade at all).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

AVG_WINDOW = 650
MIN_HISTORY = 400
ENTRY_RATIO = 0.72
EXIT_RATIO = 1.30
MAX_HOLD_SESSIONS = 750
WEIGHT = 1.0 / 7.0


def _sessions_held(ticker: str, prices: pd.DataFrame, ctx: Context) -> int:
    entered = ctx.entry_date.get(ticker)
    if entered is None:
        return 0
    entered = pd.Timestamp(entered).normalize()
    first = prices.index[0].normalize()
    if entered >= first:
        return ctx.sessions_held(ticker, prices)
    begin = (entered + pd.Timedelta(days=1)).to_datetime64().astype("datetime64[D]")
    end = first.to_datetime64().astype("datetime64[D]")
    gap = int(np.busday_count(begin, end)) if begin < end else 0
    return len(prices) + gap


class Strategy(BaseStrategy):
    universe = ["SBLK", "GNK", "DAC", "FRO", "DHT", "STNG", "TNK"]
    rebalance = "D"
    lookback = AVG_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0) > 0.0
            ratio = float("nan")
            if t in prices.columns:
                closes = prices[t].dropna().iloc[-AVG_WINDOW:]
                if len(closes) >= MIN_HISTORY:
                    mean = float(closes.mean())
                    if mean > 0.0:
                        ratio = float(closes.iloc[-1]) / mean
            if held:
                if (not np.isnan(ratio) and ratio >= EXIT_RATIO) or \
                        _sessions_held(t, prices, ctx) > MAX_HOLD_SESSIONS:
                    out[t] = 0.0
                    changed = True
                else:
                    out[t] = None
            else:
                if not np.isnan(ratio) and ratio <= ENTRY_RATIO:
                    out[t] = WEIGHT
                    changed = True
                else:
                    out[t] = None
        return out if changed else None
