"""Long-short Donchian breakout on multi-asset futures.

Paper: Kalwar, M. A. (2026), "Simple Rule-Based Trading Strategies on Bitcoin and
Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and
Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot", Zenodo.
doi:10.5281/zenodo.24689182

Rules (meta.json "rules"):
1. Each day, evaluate each of the 13 futures separately on its own daily closes
   (back-adjusted, so use ratios and returns). Each market owns an equal slice of
   1/13 of capital (our choice of markets and slices).
2. Volatility measure a: the Wilder-smoothed average (smoothing factor 1/14) of
   the absolute daily close-to-close return, standing in for the average true
   range as a fraction of price (14 days and close-only range are our choice).
3. Entry when a market is flat: go long if today's close is above the highest
   close of the previous 100 days (today excluded). Go short if today's close is
   below the lowest close of the previous 100 days.
4. Channel exit: close a long if today's close is below the lowest close of the
   previous 20 days (today excluded). Close a short if today's close is above the
   highest close of the previous 20 days. If the opposite 100-day entry is also
   triggered that day, reverse the position at once (our choice).
5. Fixed initial stop, set at entry and never moved: close a long if today's
   close is at or below entry price times (1 - 2a), and a short if at or above
   entry price times (1 + 2a), with a taken on the entry signal day. Stops are
   checked on daily closes only.
6. Size at entry: the position's notional as a fraction of the market's slice is
   min(1, 0.01 / (2a)), so hitting the stop loses about 1% of the slice. The
   portfolio weight is that fraction divided by 13, positive for long and
   negative for short. No leverage within a slice.
7. An open position keeps its entry weight until it is exited or reversed, with
   no resizing. A flat market has weight zero. If no market changes state on a
   day, make no trades. Orders fill at the next session's close.

Implementation notes
* The stop is a close-based stop. Its reference price is ctx.entry_price (the
  fill close). Its a is taken on the signal date, which is the last session
  before ctx.entry_date.
* "No resizing" is read as not trading an open position: on a day when another
  market changes state, unchanged open positions are returned as None, so they
  are not rebalanced back to their entry weight.
* A stop or channel exit leaves the market flat for that day; it can enter again
  from the next decision. A reversal happens only on an opposite 100-day breakout.
* a is an exponential average (alpha = 1/14, adjust=False) over the price window.
  lookback = 600 sessions leaves ample history for it. If a position is so old
  that its signal date has left the window, the stop cannot be evaluated and only
  the channel rules apply.
* A market with fewer than 101 closes cannot enter.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_DAYS = 100
EXIT_DAYS = 20
ATR_ALPHA = 1.0 / 14.0
STOP_MULTIPLE = 2.0
RISK_PER_TRADE = 0.01
MARKETS = [
    "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
    "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F",
]


class Strategy(BaseStrategy):
    universe = MARKETS
    rebalance = "D"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        target: dict[str, float | None] = {}
        changed = False

        for ticker in self.universe:
            held = ctx.holdings.get(ticker, 0.0)
            # Default: keep an open position untouched, or stay flat.
            target[ticker] = None if held != 0.0 else 0.0

            closes = prices[ticker].dropna()
            if len(closes) < ENTRY_DAYS + 1:
                continue

            close = float(closes.iloc[-1])
            previous = closes.iloc[:-1]
            entry_window = previous.iloc[-ENTRY_DAYS:]
            exit_window = previous.iloc[-EXIT_DAYS:]
            breakout_up = close > float(entry_window.max())
            breakout_down = close < float(entry_window.min())
            vol = closes.pct_change().abs().ewm(alpha=ATR_ALPHA, adjust=False).mean()

            # direction: +1 open long, -1 open short, 0 exit, None no change.
            direction: int | None = None
            if held == 0.0:
                if breakout_up:
                    direction = 1
                elif breakout_down:
                    direction = -1
            elif held > 0.0:
                if breakout_down:
                    direction = -1
                elif close < float(exit_window.min()) or self._stopped(ticker, 1, close, vol, ctx):
                    direction = 0
            else:
                if breakout_up:
                    direction = 1
                elif close > float(exit_window.max()) or self._stopped(ticker, -1, close, vol, ctx):
                    direction = 0

            if direction is None:
                continue

            if direction == 0:
                target[ticker] = 0.0
                changed = True
                continue

            a = float(vol.iloc[-1])
            if not a > 0.0:
                continue
            fraction = min(1.0, RISK_PER_TRADE / (STOP_MULTIPLE * a))
            target[ticker] = float(direction * fraction / len(self.universe))
            changed = True

        return target if changed else None

    def _stopped(
        self, ticker: str, side: int, close: float, vol: pd.Series, ctx: Context
    ) -> bool:
        """True if the close has reached the fixed initial stop (side: +1 long, -1 short)."""
        signal_vol = vol[vol.index < ctx.entry_date[ticker]]
        if signal_vol.empty:
            return False
        distance = STOP_MULTIPLE * float(signal_vol.iloc[-1])
        entry = float(ctx.entry_price[ticker])
        if side > 0:
            return close <= entry * (1.0 - distance)
        return close >= entry * (1.0 + distance)
