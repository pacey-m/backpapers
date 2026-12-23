"""Nuclear equities reversal after large announcement-type moves.

Paper: De Marte, F. (2026), "Reversal after Commercial Agreements: Evidence
from Nuclear Equities", SSRN working paper. doi:10.2139/ssrn.7812020

Rules (meta.json "rules"):
1. Universe of stocks: CCJ, UEC, UUUU, LEU, BWXT, NXE. URA is the sector
   benchmark and hedge. Decisions are taken daily at the close.
2. For each stock s and day t compute the excess return e(s,t) = stock
   close-to-close return minus URA close-to-close return.
3. Compute sigma(s,t) as the standard deviation of e(s, t-60..t-1), the 60
   sessions before t. Event if |e(s,t)| / sigma(s,t) >= 2.5 and the stock has
   no open position.
4. On an event day, enter the opposite position at the next close (engine
   convention): short if e>0, long if e<0. Stock weight is +/-0.20 of NAV.
5. Hold each position for 10 sessions from entry, then close it. No stops.
   Ignore new events in a stock while it is held.
6. Allow at most 4 concurrent stock positions. If more events occur, take
   those with the largest |z| and skip the rest.
7. Hedge: URA weight = minus the sum of the open stock weights (net sector
   exposure neutralised). Gross exposure is at most 1.6.
8. Remaining capital is held in cash. The strategy is flat when there are no
   events, which is expected to be most of the time.

Implementation notes
* Returns are close-to-close (p_t / p_{t-1} - 1), with no forward filling.
  A stock with a missing price or too little history (fewer than 60 prior
  excess returns) or a zero sigma has no event that day.
* sigma uses the sample standard deviation (ddof=1) of the 60 excess returns
  before t; e(s,t) itself is excluded.
* Holding period: the exit order is sent when ctx.sessions_held reaches 9, so
  it fills at the close of the 10th session after the entry session (orders
  fill at the next close). The position therefore earns exactly 10 sessions
  of returns. No stops (exits are purely time-based).
* Open positions are read from ctx.holdings. Kept stock positions are passed
  as None (not traded, drifting with price). A stock exiting today is still
  open at t, so an event in it today is ignored. Slots freed by today's exits
  can be filled by today's events; the cap of 4 counts positions open after
  this decision. Ties in |z| are broken by ticker.
* The URA hedge is recomputed every session while positions are open, as
  minus the sum of the current (drifted) weights of the kept stocks plus the
  nominal weights of new entries. With nominal weights the gross is at most
  4 x 0.20 + 0.80 = 1.6. Only if price drift pushed the gross above the
  engine limit of 2.0 is the hedge trimmed to stay within it (engine
  safeguard, not a strategy rule).
* When nothing is held and no event fires, None is returned (no trade).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

STOCKS = ["CCJ", "UEC", "UUUU", "LEU", "BWXT", "NXE"]
HEDGE = "URA"
SIGMA_WINDOW = 60
Z_THRESHOLD = 2.5
STOCK_WEIGHT = 0.20
HOLD_SESSIONS = 10
MAX_POSITIONS = 4
ENGINE_MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["CCJ", "UEC", "UUUU", "LEU", "BWXT", "NXE", "URA"]
    rebalance = "D"
    lookback = 80

    def _events(self, prices: pd.DataFrame, exclude: set[str]) -> list[tuple[float, str, float]]:
        """Return (|z|, ticker, e) for today's events in stocks not in ``exclude``."""
        rets = prices / prices.shift(1) - 1.0
        excess = rets[STOCKS].sub(rets[HEDGE], axis=0)
        events = []
        for s in STOCKS:
            if s in exclude:
                continue
            e_now = excess[s].iloc[-1]
            past = excess[s].iloc[-(SIGMA_WINDOW + 1):-1]
            if len(past) < SIGMA_WINDOW or past.isna().any() or pd.isna(e_now):
                continue
            sigma = float(past.std())
            if not math.isfinite(sigma) or sigma <= 0.0:
                continue
            z = abs(float(e_now)) / sigma
            if z >= Z_THRESHOLD:
                events.append((z, s, float(e_now)))
        events.sort(key=lambda x: (-x[0], x[1]))
        return events

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = {s: float(ctx.holdings[s]) for s in STOCKS if ctx.holdings.get(s, 0.0) != 0.0}
        exits = [s for s in held if ctx.sessions_held(s, prices) >= HOLD_SESSIONS - 1]
        kept = {s: w for s, w in held.items() if s not in exits}

        slots = MAX_POSITIONS - len(kept)
        events = self._events(prices, exclude=set(held)) if slots > 0 else []
        entries = {s: (-STOCK_WEIGHT if e > 0 else STOCK_WEIGHT) for _, s, e in events[:slots]}

        if not held and not entries:
            if ctx.holdings.get(HEDGE, 0.0) != 0.0:
                return {HEDGE: 0.0}
            return None

        out: dict[str, float | None] = {}
        for s in kept:
            out[s] = None
        for s in exits:
            out[s] = 0.0
        for s, w in entries.items():
            out[s] = float(w)

        stock_sum = sum(kept.values()) + sum(entries.values())
        hedge = -stock_sum
        stock_gross = sum(abs(w) for w in kept.values()) + sum(abs(w) for w in entries.values())
        room = max(ENGINE_MAX_GROSS - stock_gross, 0.0)
        if abs(hedge) > room:
            hedge = math.copysign(room, hedge)
        out[HEDGE] = float(hedge)
        return out
