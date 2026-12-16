"""Channel breakout on 18 commodity futures (a trading system: enter on a breakout, hold until the opposite one).

Paper: Szakmary, A. C., Shen, Q. and Sharma, S. C. (2010), "Trend-following
trading strategies in commodity futures: A re-examination", Journal of Banking
& Finance 34(2), 409-426.

Rules (meta.json "rules"):
1. Every session, for each commodity, compare the settlement price with the
   highest and lowest settlements of the previous 50 sessions.
2. A close above the 50-session high opens a long position (or turns a short
   into a long); a close below the 50-session low opens a short (or turns a long
   into a short). Otherwise the position is left as it is ("no change"), so a
   position is held until the opposite breakout.
3. Size at entry: (40% / 18) divided by the market's annualised volatility
   (exponentially weighted, centre of mass 60 sessions), capped at 2/18 of NAV
   per market.
4. Held positions drift with prices; if the whole book's gross exposure would
   exceed 195% of NAV, every position is scaled down to 195%.
5. Margin is idle cash, which earns nothing.

lookback = 130 sessions: 51 prices for the channel, the rest for the volatility.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

CHANNEL = 50
TARGET_VOL = 0.40
VOL_COM = 60
CAP = 2.0          # per market at entry: CAP / 18 of NAV
MAX_GROSS = 1.95   # whole book, a little under the engine's 2.0 limit
MARKETS = ["CL", "NG", "RB", "HO",                    # energy
           "GC", "SI", "HG", "PL", "PA",              # metals
           "ZC", "ZS", "ZW", "KE", "ZM", "ZL",        # grains and oilseeds
           "LE", "HE", "GF"]                          # livestock


class Strategy(BaseStrategy):
    universe = [f"{m}=F" for m in MARKETS]
    rebalance = "D"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        n = len(self.universe)
        last = prices.iloc[-1]
        prior = prices.iloc[-1 - CHANNEL:-1]
        high, low = prior.max(), prior.min()
        sigma = prices.pct_change(fill_method=None).iloc[1:].ewm(com=VOL_COM).std().iloc[-1] * math.sqrt(252)
        out: dict[str, float | None] = {}
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0)
            if pd.isna(last[t]) or pd.isna(high[t]) or pd.isna(low[t]):
                out[t] = None
                continue
            if last[t] > high[t]:
                side = 1.0
            elif last[t] < low[t]:
                side = -1.0
            else:
                out[t] = None                          # no breakout: keep what we hold
                continue
            if held * side > 0:
                out[t] = None                          # already on that side
                continue
            s = sigma[t]
            if pd.isna(s) or s <= 0:
                out[t] = None
                continue
            out[t] = side * min(TARGET_VOL / n / float(s), CAP / n)
        # Held positions drift with prices; if the book would exceed MAX_GROSS, scale everything down.
        book = {t: (ctx.holdings.get(t, 0.0) if w is None else w) for t, w in out.items()}
        gross = sum(abs(w) for w in book.values())
        if gross > MAX_GROSS:
            return {t: w * MAX_GROSS / gross for t, w in book.items()}
        return out
