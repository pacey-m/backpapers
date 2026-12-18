"""Weekend tokenized-gold return drift (PAXG).

Paper: Bugan, M. F. (2026), "Weekend Price Discovery in Tokenized Gold:
Information, Noise and Geopolitical Risk", Uluslararasi Sosyal ve Ekonomik
Calismalar Dergisi 7(2), 380-403. doi:10.62001/gsijses.2067804

Rules (meta.json "rules"):
1. Universe: PAXG-USD only, on the crypto calendar (every UTC day is a session
   closing at 24:00 UTC).
2. Decision on each Sunday session close: weekend return
   R = close(Sunday) / close(Friday) - 1, where close(Friday) is the Friday
   session close, i.e. the Saturday 00:00 UTC price, roughly when gold shuts.
3. If R > 0, set target weight +1.0. If R < 0, set target weight -1.0. If
   R == 0, set 0. The order fills at the next session's close (Monday).
4. Decision on each Monday session close: set the weight to 0 (flat). The exit
   fills at Tuesday's close, so the position earns the Monday-close to
   Tuesday-close return.
5. On all other days the target weight is 0. The strategy is therefore in the
   market about one day a week and flat otherwise.
6. No leverage beyond 1.0. Crypto costs (25 bps per unit traded) and short
   financing apply as per the engine.

Implementation notes
* Sundays are identified by the UTC weekday of the decision date
  (ctx.date.day_of_week == 6). The Friday session close is the row dated
  exactly two calendar days before the Sunday; if that row is missing or a
  close is NaN / non-positive, the weight is 0.
* Every day returns an explicit target (0 except after a Sunday decision).
  Re-sending 0 while already flat trades nothing and costs nothing.
* lookback = 10 days is ample for the two-session comparison.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "PAXG-USD"
SUNDAY = 6
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(ctx.date)
        if date.day_of_week != SUNDAY:
            return {TICKER: 0.0}

        close = prices[TICKER].dropna()
        if len(close) < 3:
            return {TICKER: 0.0}
        index = close.index.normalize()
        friday = date.normalize() - pd.Timedelta(days=2)
        if index[-1] != date.normalize() or friday not in index:
            return {TICKER: 0.0}

        sunday_close = float(close.iloc[-1])
        friday_close = float(close[index == friday].iloc[-1])
        if not (math.isfinite(sunday_close) and math.isfinite(friday_close)) or friday_close <= 0.0:
            return {TICKER: 0.0}

        weekend_return = sunday_close / friday_close - 1.0
        if weekend_return > 0.0:
            return {TICKER: POSITION}
        if weekend_return < 0.0:
            return {TICKER: -POSITION}
        return {TICKER: 0.0}
