"""Tokenized gold weekend move fade.

Paper: Japlani, A., Hendrawaty, E. and Febrianto, I. (2026), "When the Gold
Market Sleeps: Weekend Price Signals from Tokenized Gold", Scientific Annals of
Economics and Business. doi:10.47743/saeb-2026-0045

Rules (meta.json "rules"):
1. Universe: PAXG-USD only, on the 24/7 crypto calendar (each UTC day is a
   session closing at 24:00 UTC). Rebalance daily.
2. On each Sunday session (the last day of the weekend), compute the weekend
   return r = close(Sunday) / close(previous Friday) - 1.
3. If r >= +0.5%, set the target weight to -1.0 (short PAXG). If r <= -0.5%,
   set the target weight to +1.0 (long PAXG). Otherwise set it to 0.
4. On the Monday session decision, set the weight to 0, so the position is held
   for one session only. Orders fill at the next session's close, so the trade
   runs from Monday close to Tuesday close.
5. On all other days (Tuesday to Saturday) the weight is 0.
6. Expected to be in the market about 20 to 25% of weeks, depending on how
   often the weekend move exceeds the threshold.

Implementation notes
* Sunday is detected from the decision date (UTC day of week 6). The previous
  Friday is the session exactly two calendar days before the Sunday row; if it
  is missing from the window or either close is missing or non-positive, the
  strategy stays flat.
* Every non-Sunday decision returns weight 0. Re-sending 0 when already flat
  trades nothing, so it costs nothing.
* lookback = 7 days comfortably covers Friday to Sunday.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "PAXG-USD"
THRESHOLD = 0.005
SUNDAY = 6


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 7

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if pd.Timestamp(ctx.date).day_of_week != SUNDAY or len(prices) == 0:
            return {TICKER: 0.0}

        col = prices[TICKER]
        sunday_ts = prices.index[-1]
        friday_ts = sunday_ts - pd.Timedelta(days=2)
        if friday_ts not in prices.index:
            return {TICKER: 0.0}

        sunday_close = float(col.iloc[-1])
        friday_close = float(col.loc[friday_ts])
        if (
            math.isnan(sunday_close)
            or math.isnan(friday_close)
            or friday_close <= 0.0
        ):
            return {TICKER: 0.0}

        r = sunday_close / friday_close - 1.0
        if r >= THRESHOLD:
            return {TICKER: -1.0}
        if r <= -THRESHOLD:
            return {TICKER: 1.0}
        return {TICKER: 0.0}
