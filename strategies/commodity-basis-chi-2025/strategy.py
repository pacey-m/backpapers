"""Weekly commodity futures basis spread.

Paper: Chi, Y., El-Jahel, L. and Vu, T. (2026), "News Sentiment and Commodity
Futures Investing", Journal of Futures Markets. doi:10.2139/ssrn.7827262

Rules (meta.json "rules"):
1. Universe: the 20 commodity futures listed in the instruments, which are the
   paper's markets that are available here.
2. Decide once a week, on the last session of the week (normally Friday).
3. For each market, take the basis signal as the annualised roll yield of the
   front contract against the next contract on the decision date (positive =
   backwardation). This is the inverse of the usual basis, next price over front
   price minus one, so a higher value means a lower basis (our choice of formula
   and annualisation). If the value is missing that day, use the latest one from
   the previous five sessions; if there is none, leave the market out that week
   (our choice).
4. Rank the n markets with a signal and set k to n divided by four, rounded down
   (5 when all 20 are available). The long group is the k markets with the
   highest roll yield (most backwardated, lowest basis) and the short group is
   the k markets with the lowest roll yield (highest basis). If fewer than 8
   markets have a signal, hold nothing (our choice).
5. Give each long market a weight of +1/k and each short market a weight of
   -1/k, so each leg is 100% of NAV in notional and gross exposure is 200%
   (equal weighting is our choice). All other markets have zero weight.
6. Trade at the close of the next session (normally Monday) and hold for one
   week, until the following week's portfolio replaces it.

Implementation notes
* The signal is ctx.carry (the engine's roll yield, sign unchanged). A missing
  value is filled from ctx.carry_history over the five sessions before the
  decision date.
* A market also needs a price on the decision date or in the five sessions
  before it.
* Markets are sorted once by roll yield, highest first, with a stable sort, so
  ties keep the order of the instrument list. Longs are the first k and shorts
  the last k, so the two groups never overlap.
* Every decision returns a weight for all 20 markets, zero if not selected.
* Weekly timing and next-session execution are handled by the engine.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FILL_SESSIONS = 5
GROUPS = 4
MIN_MARKETS = 8


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "ZL=F",
        "GF=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "W"
    lookback = FILL_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signals = self._signals(prices, ctx)
        target = {t: 0.0 for t in self.universe}
        if len(signals) < MIN_MARKETS:
            return target

        k = len(signals) // GROUPS
        ranked = sorted(signals, key=lambda t: signals[t], reverse=True)
        for ticker in ranked[:k]:
            target[ticker] = 1.0 / k
        for ticker in ranked[-k:]:
            target[ticker] = -1.0 / k
        return target

    def _signals(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        """Latest roll yield per market, in instrument-list order."""
        recent_prices = prices.iloc[-(FILL_SESSIONS + 1):]
        history = ctx.carry_history
        earlier = None
        if history is not None:
            earlier = history.loc[history.index < ctx.date].iloc[-FILL_SESSIONS:]

        signals: dict[str, float] = {}
        for ticker in self.universe:
            if not recent_prices[ticker].notna().any():
                continue
            value = ctx.carry.get(ticker)
            if (value is None or not math.isfinite(value)) and earlier is not None and ticker in earlier.columns:
                known = earlier[ticker].dropna()
                value = known.iloc[-1] if len(known) else None
            if value is not None and math.isfinite(value):
                signals[ticker] = float(value)
        return signals
