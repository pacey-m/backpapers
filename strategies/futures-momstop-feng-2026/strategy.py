"""Cross-asset futures momentum with volatility stops.

Paper: Feng, Y., Dai, J., Pan, L., Lau, N., Xu, J. and Liu, Y. (2026),
"Governed Self-Evolution for Autonomous Investing: A Multi-Agent LLM System
with an Invariant Core", arXiv:2610.30557.

Rules (meta.json "rules"):
1. The function is called every session. A rebalance day is the first session of
   a calendar week: the ISO year-week of the current date differs from that of
   the previous session in the price history.
2. Momentum score of each market, with t the current session:
   price[t-5] / price[t-131] - 1, which is the return over 126 sessions ending
   5 sessions ago. A market is eligible only if it has positive, non-missing
   prices for this calculation and for the current session.
3. On a rebalance day, rank the eligible markets by score. The 5 highest are the
   long candidates, each with target weight +0.09 (9% of NAV in notional). The
   5 lowest are the short candidates, each with target weight -0.09. All other
   markets get weight 0. If fewer than 10 markets are eligible, hold nothing.
4. Volatility measure for a position: the mean absolute daily close-to-close
   return over the 14 daily returns ending on the session before the position's
   entry date (the decision date of the order that opened it). The stop distance
   is 2 times this value and stays fixed while the position is open.
5. Stop check, every session, for each open position: compute the return
   r = price[today] / price[entry date] - 1 from the adjusted price series. A
   long position is stopped if r <= -distance. A short position is stopped if
   r >= +distance.
6. On a session that is not a rebalance day: if no position is stopped, return
   no change. If any is stopped, set the stopped markets to 0 and keep every
   other open position at its +0.09 or -0.09 target. No new positions are opened
   on these days.
7. A stopped market stays flat until the next rebalance day, when it may be
   selected again. If a position's stop is hit on a rebalance day itself, that
   market gets weight 0 for the coming week even if it is selected, and it is
   not replaced by another market.
8. A market that stays selected with the same sign from one week to the next
   keeps its original entry date and stop. A change of sign is a new position.
9. Gross exposure is at most 90% of NAV (45% long, 45% short) and lower after
   stops. Trades execute at the next session's close.

Implementation notes
* Stops are close-based: they are checked on daily closes only.
* ctx.entry_date is the session on which the opening order was filled. The
  rules define the entry date as the decision date of that order, which is one
  session earlier. If ctx.entry_date is not in the price index, the last session
  on or before it is taken as the fill session.
* The stop uses only ratios of the back-adjusted series, never ctx.entry_price.
  It is recomputed from the same sessions each day, so it stays fixed.
* A held market whose current or entry-date price is missing or non-positive is
  not stop-checked that day. Volatility returns use positive prices only.
* lookback = 600 sessions so that the entry date of a long-held position stays
  in the window. A position older than the window is not stop-checked.
* Ranking ties are broken by ticker name.
* With no positions, nothing happens until the first rebalance day.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_SESSIONS = 126
SKIP_SESSIONS = 5
N_SIDE = 5
WEIGHT = 0.09
VOL_RETURNS = 14
STOP_MULTIPLE = 2.0
FILL_LAG = 1  # sessions from the decision date to the fill


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "D"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        stopped = {
            ticker
            for ticker, held in ctx.holdings.items()
            if self._is_stopped(prices[ticker], ctx.entry_date[ticker], held)
        }

        if not self._is_rebalance_day(prices.index):
            if not stopped:
                return None
            return {
                ticker: 0.0 if ticker in stopped else (WEIGHT if held > 0 else -WEIGHT)
                for ticker, held in ctx.holdings.items()
            }

        target = self._momentum_targets(prices)
        for ticker in stopped:
            target[ticker] = 0.0
        return target

    def _is_rebalance_day(self, index: pd.DatetimeIndex) -> bool:
        if len(index) < 2:
            return False
        current = tuple(index[-1].isocalendar())[:2]
        previous = tuple(index[-2].isocalendar())[:2]
        return current != previous

    def _momentum_targets(self, prices: pd.DataFrame) -> dict[str, float]:
        if len(prices) < MOMENTUM_SESSIONS + SKIP_SESSIONS + 1:
            return {}
        current = prices.iloc[-1]
        recent = prices.iloc[-1 - SKIP_SESSIONS]
        past = prices.iloc[-1 - SKIP_SESSIONS - MOMENTUM_SESSIONS]

        scores = {
            ticker: float(recent[ticker] / past[ticker] - 1.0)
            for ticker in self.universe
            if current[ticker] > 0 and recent[ticker] > 0 and past[ticker] > 0
        }
        if len(scores) < 2 * N_SIDE:
            return {}

        ranked = sorted(scores, key=lambda ticker: (-scores[ticker], ticker))
        target = {ticker: WEIGHT for ticker in ranked[:N_SIDE]}
        target.update({ticker: -WEIGHT for ticker in ranked[-N_SIDE:]})
        return target

    def _is_stopped(self, series: pd.Series, filled_on: pd.Timestamp, held: float) -> bool:
        filled = int(series.index.searchsorted(filled_on, side="right")) - 1
        entry = filled - FILL_LAG
        # VOL_RETURNS returns need VOL_RETURNS + 1 prices ending before the entry date.
        start = entry - VOL_RETURNS - 1
        if start < 0:
            return False

        current = series.iloc[-1]
        base = series.iloc[entry]
        if not (current > 0 and base > 0):
            return False

        window = series.iloc[start:entry]
        window = window.where(window > 0)
        daily = (window / window.shift(1) - 1.0).dropna()
        if daily.empty:
            return False

        distance = STOP_MULTIPLE * float(daily.abs().mean())
        change = float(current / base - 1.0)
        return change <= -distance if held > 0 else change >= distance
