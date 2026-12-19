"""Bitcoin-led contagion: next-day altcoin basket following Bitcoin's move.

Paper: Jiang, S., Zhou, J. and Qiu, S. (2022), "Is there any correlation between
digital currency price fluctuation? Based on the DCC-GARCH and wavelet coherence
analysis", Economic Research-Ekonomska Istrazivanja.
doi:10.1080/1331677x.2022.2134901

Rules (meta.json "rules"):
1. Decide once per UTC day, at the daily close, using the closes of BTC-USD,
   ETH-USD, XRP-USD and LTC-USD.
2. Signal: Bitcoin's 1-day close-to-close return r_btc on the decision date.
   Optionally smooth it as the sum of the last 2 daily returns; the base case
   uses the 1-day return only.
3. If r_btc > 0, set weights of +1/3 on each of ETH-USD, XRP-USD and LTC-USD
   (total gross 1.0).
4. If r_btc < 0, set weights of -1/3 on each of the three altcoins.
5. If r_btc is exactly 0, keep the previous weights.
6. BTC-USD always has weight 0. There is no leverage beyond gross 1.0.
   Positions are reset each day, and the engine executes at the next session
   close.

Implementation notes
* Base case only: the signal is the 1-day return from the last two BTC closes
  (the optional 2-day smoothing is not used).
* "Positions are reset each day": on every day with a non-zero signal the full
  target weights are returned, so drifted positions are rebalanced back to 1/3.
* r_btc exactly 0 (or not finite) returns None, keeping the previous weights;
  with no prior position this means staying in cash.
* Crypto runs on the 24/7 calendar (one session per UTC day).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "BTC-USD"
BASKET = ["ETH-USD", "XRP-USD", "LTC-USD"]
LEG = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        btc = prices[SIGNAL]
        if len(btc) < 2:
            return None
        prev, last = float(btc.iloc[-2]), float(btc.iloc[-1])
        if not (math.isfinite(prev) and math.isfinite(last)) or prev <= 0.0:
            return None
        r_btc = last / prev - 1.0
        if r_btc > 0.0:
            side = LEG
        elif r_btc < 0.0:
            side = -LEG
        else:
            return None
        out = {t: side for t in BASKET}
        out[SIGNAL] = 0.0
        return out
