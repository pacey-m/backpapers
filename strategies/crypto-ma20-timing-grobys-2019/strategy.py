"""20-day moving average timing on major cryptocurrencies.

Paper: Grobys, K., Ahmed, S. and Sapkota, N. (2019), "Technical trading rules
in the cryptocurrency market", Finance Research Letters.
doi:10.1016/j.frl.2019.101396

Rules (meta.json "rules"):
1. Universe: the 11 listed cryptocurrencies. Each has an equal slice of 1/11
   of NAV.
2. Each UTC day, at the close, compute for each coin the 20-day simple moving
   average of daily closes (including today).
3. If the coin's close is above its 20-day SMA, hold a long position equal to
   its slice (1/11) for the next day; otherwise hold 0 in that coin (cash).
4. Never short. Uninvested slices stay in cash earning nothing. Total gross
   exposure is at most 1.
5. Coins without 20 days of history on a date are given weight 0 (their slice
   stays in cash).

Implementation notes
* Crypto calendar: every UTC day is a session, so the 20-day SMA uses the last
  20 daily closes, today's included.
* Rule 3 is read literally: every day each "on" coin is set back to exactly
  1/11 of NAV (rather than left to drift between signal changes). The slice
  stays 1/11 however many coins are on, so exposure ranges from 0 to 1.
* A coin is treated as lacking history (weight 0) if any of its last 20 closes
  is missing or there are fewer than 20 rows.
* The engine fills the order at the next session's close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 20
UNIVERSE = [
    "BTC-USD",
    "ETH-USD",
    "XRP-USD",
    "LTC-USD",
    "BCH-USD",
    "XLM-USD",
    "EOS-USD",
    "TRX-USD",
    "XMR-USD",
    "DASH-USD",
    "ADA-USD",
]
SLICE = 1.0 / len(UNIVERSE)


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        window = prices.iloc[-SMA_DAYS:]
        for t in self.universe:
            if t not in window.columns or len(window) < SMA_DAYS:
                out[t] = 0.0
                continue
            closes = window[t]
            if closes.isna().any():
                out[t] = 0.0
                continue
            sma = float(closes.mean())
            close = float(closes.iloc[-1])
            out[t] = SLICE if close > sma else 0.0
        return out
