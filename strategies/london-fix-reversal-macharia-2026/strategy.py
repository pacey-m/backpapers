"""London 4pm fix reversal in currency ETFs.

Paper: Macharia, D. (2026), "The Merchant's Ledger of the Market: What One Caravan,
Two Machines and Four Million Tests Learned About Price, Crowds and Time", Zenodo
(Matawis AI working paper). doi:10.5281/zenodo.25613656. The paper measures the
pattern; the trading rule below is Backpapers' own.

Rules (meta.json "rules"):
1. Universe: FXE, FXB, FXA and FXY on 1-minute bars. Each has a fixed slice of 25%
   of NAV (our choice of instruments and equal weights); capital that is not in a
   position stays in cash.
2. On each NYSE session, find the US Eastern time T that corresponds to 16:00 in
   London on that date: 11:00 normally, and 12:00 in the weeks when the United
   States is on daylight saving time and the United Kingdom is not. The strategy is
   called at 11:00, 11:03, 12:00 and 12:03, and acts only on the two calls that
   match that day's T and T+3 minutes; the other calls change nothing.
3. Signal, at time T, separately for each ETF: r = P(T) / P(T - 10 minutes) - 1,
   where P(t) is the close of the last 1-minute bar of the same day completed by
   time t.
4. Entry, decided at T and filled one minute later: set the ETF's weight to -25% if
   r > 0 and to +25% if r < 0. If r = 0 or either price is missing, the weight is 0.
   There is no minimum size of move and no other filter (our choice).
5. Exit, decided at T+3 minutes and filled at T+4 minutes: set all weights to 0.
   There is one round trip per day at most, no stop and nothing held overnight (our
   choice of exact exit minute).

Implementation notes
* T is found by converting 16:00 Europe/London on the decision date to
  America/New_York.
* Bars are indexed by their end time, so P(t) is the latest non-missing close of the
  same day with an index at or before t. If no bar traded between T-10 and T, both
  prices are the same bar, r = 0 and there is no position.
* UK holidays are not excluded.
* "Change nothing" is returned as None.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.25
SIGNAL_MINUTES = 10
HOLD_MINUTES = 3


class Strategy(BaseStrategy):
    universe = ["FXE", "FXB", "FXA", "FXY"]
    rebalance = "I"
    decision_times = ["11:00", "11:03", "12:00", "12:03"]
    bar = "1Min"
    fields = ["close"]
    # Enough 1-minute bars to reach from 12:00 back to the 09:30 open.
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        now = ctx.time
        fix = pd.Timestamp(
            year=now.year, month=now.month, day=now.day, hour=16, tz="Europe/London"
        ).tz_convert("America/New_York")
        since_fix = (now.hour * 60 + now.minute) - (fix.hour * 60 + fix.minute)

        if since_fix == HOLD_MINUTES:
            return {ticker: 0.0 for ticker in self.universe}
        if since_fix != 0:
            return None

        today = prices.loc[(prices.index >= now.normalize()) & (prices.index <= now)]
        earlier = today.loc[today.index <= now - pd.Timedelta(minutes=SIGNAL_MINUTES)]

        target: dict[str, float] = {}
        for ticker in self.universe:
            end = today[ticker].dropna()
            start = earlier[ticker].dropna()
            target[ticker] = 0.0
            if end.empty or start.empty:
                continue
            p_end = float(end.iloc[-1])
            p_start = float(start.iloc[-1])
            if p_end <= 0.0 or p_start <= 0.0:
                continue
            move = p_end / p_start - 1.0
            if move > 0.0:
                target[ticker] = -SLICE
            elif move < 0.0:
                target[ticker] = SLICE
        return target
