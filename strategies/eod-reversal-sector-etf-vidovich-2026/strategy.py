"""End-of-day reversal across sector ETFs (last half hour).

Paper: Vidovich, A. and Zerjal, Z. (2026), "The End-of-Day Reversal After 2019:
A Pre-Registered Test on S&P 500 Stocks Excluding Heavily Traded Names",
arXiv:2611.09286.

Rules (meta.json "rules"):
1. Universe: the nine ETFs XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, using
   30-minute bars from the regular session (09:30-16:00 US Eastern).
2. Sessions: trade only on full sessions. On early-close days, or on any day
   when an ETF lacks the bars needed below, hold no positions.
3. Decision at 15:30 (orders fill at 15:31). For each ETF, compute the sorting
   return ROD3 = P(15:00) / prior close - 1. P(15:00) is the close of the
   14:30-15:00 bar. The prior close is the close of the previous session's last
   bar (15:30-16:00). The 15:00-15:30 half hour is skipped on purpose and does
   not enter the signal.
4. Rank ROD3 across the nine ETFs from 1 (lowest) to 9 (highest), with ties
   broken by ticker order. Scale the ranks to q in [-0.5, 0.5] as
   q = (rank - 1) / 8 - 0.5.
5. Raw weight of each ETF = -(q - mean(q)): losers (low ROD3) are long and
   winners are short. Scale the weights so that the sum of absolute weights
   equals 1.0, i.e. 0.5 long and 0.5 short; the portfolio is dollar-neutral.
6. Decision at close-1 (15:59; orders fill at the 16:00 close): set every
   weight to 0. No position is held overnight.
7. Any capital not deployed sits in cash and earns nothing.

Implementation notes
* Bars are indexed by their END time, so P(15:00) is the bar stamped 15:00 of
  the decision day and the prior close is the bar stamped 16:00 of the
  previous session in the window.
* The "15:30" decision is skipped by the engine on early-close days, so on
  those days no position is opened (rule 2). The close-1 decision flattens
  everything on every session, early closes included.
* Simplest reading of rule 3: the prior close must be the previous session's
  15:30-16:00 bar. If the previous session closed early (no 16:00 bar), or any
  ETF has a missing/NaN 15:00 bar or prior close, no position is taken that day.
  The first session in the data has no prior close, so no position either.
* Any decision other than 15:30 (close-1, or the engine's forced initial
  decision) returns all zeros, i.e. flat.
* lookback = 40 bars covers today's bars up to 15:30 plus the whole previous
  session (13 bars).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
SIGNAL_BAR_END = pd.Timedelta(hours=15)            # close of the 14:30-15:00 bar
PRIOR_CLOSE_BAR_END = pd.Timedelta(hours=16)       # close of the 15:30-16:00 bar
GROSS = 1.0


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "I"
    decision_times = ["15:30", "close-1"]
    bar = "30Min"
    fields = ["close"]
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        now = ctx.time if ctx.time is not None else prices.index[-1]
        if not (now.hour == 15 and now.minute == 30):
            return flat  # close-1 (or any other decision): be flat

        today = now.normalize()
        days = prices.index.normalize()
        prev_days = days[days < today]
        if len(prev_days) == 0:
            return flat
        prev_day = prev_days.max()

        signal_ts = today + SIGNAL_BAR_END
        prior_ts = prev_day + PRIOR_CLOSE_BAR_END
        if signal_ts not in prices.index or prior_ts not in prices.index:
            return flat

        p_signal = prices.loc[signal_ts, self.universe].astype(float)
        p_prior = prices.loc[prior_ts, self.universe].astype(float)
        if p_signal.isna().any() or p_prior.isna().any() or (p_prior <= 0).any():
            return flat

        rod3 = p_signal / p_prior - 1.0
        rank = rod3.rank(method="first")  # ties: earlier ticker gets lower rank
        n = len(self.universe)
        q = (rank - 1.0) / (n - 1) - 0.5
        raw = -(q - q.mean())
        gross = float(raw.abs().sum())
        if gross <= 0.0:
            return flat
        w = raw * (GROSS / gross)
        return {t: float(w[t]) for t in self.universe}
