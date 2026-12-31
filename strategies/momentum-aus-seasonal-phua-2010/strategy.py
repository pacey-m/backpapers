"""January and July momentum reversal (loser rebound).

Paper: Phua, V., Chan, H., Faff, R. W. and Hudson, R. S. (2010), "The influence
of time, seasonality and market state on momentum: insights from the Australian
stock market", Applied Financial Economics 20(20), 1547-1563.
doi:10.1080/09603107.2010.510463

Rules (meta.json "rules"):
1. Ranking dates are Wednesdays. For a ranking Wednesday f, each stock's
   formation return is its close on the last session on or before f, divided by
   its close on the first session on or after f minus 182 calendar days
   (26 weeks), minus 1. If f is not a session, the end price is that of the last
   session before it.
2. For each ranking Wednesday, sort the stocks that are S&P 500 members on the
   decision date and have both prices by formation return into deciles. The
   winner decile is the top tenth and the loser decile the bottom tenth, each
   with floor(N/10) stocks (our choice of rounding).
3. A cohort ranked on Wednesday f starts one week later, on f plus 7 days, and
   is held for 26 weeks. For an execution date x, the live cohorts are those
   with ranking Wednesdays f satisfying x minus 189 days < f <= x minus 7 days,
   which gives 26 overlapping cohorts.
4. Each cohort is the reverse of the authors' momentum portfolio: equal-weighted
   long positions in the loser decile and equal-weighted short positions in the
   winner decile. The portfolio is the average of the 26 cohorts (each weighted
   1/26), with 100% of NAV long and 100% short before netting stocks that appear
   on both sides.
5. The portfolio is held only over the returns of January and July: from the
   close of the last session of December to the close of the last session of
   January, and from the close of the last session of June to the close of the
   last session of July. In all other months all weights are zero, so the
   strategy is out of the market about ten months in twelve.
6. Orders are decided one session before they execute. On decision date d, let x
   be the next weekday after d and y the next weekday after x. If y is in January
   or July, the portfolio is active. Set new target weights when the active state
   starts, when it ends (all zeros), and, while active, on each d that is a
   Tuesday (execution on Wednesday). On other days make no change (our choice of
   timing within the engine).

Implementation notes
* Weekdays are Monday to Friday; no holiday calendar is used.
* "The active state starts" means d is active and the positions are flat; "it
  ends" means d is not active and positions are open. A Tuesday holiday skips
  that week's rebalance.
* Members on the decision date are the columns of ``prices``; only stocks with a
  close on d get weight.
* A cohort with fewer than 10 valid stocks, or whose formation window starts
  before the price window, is skipped and the average is over the others.
* Each stock's weight is netted across cohorts. Ties in formation return are
  broken by ticker.
* lookback = 280 sessions covers the roughly 390 calendar days needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ACTIVE_MONTHS = (1, 7)
REBALANCE_WEEKDAY = 1  # Tuesday (Monday = 0)
RANKING_WEEKDAY = 2  # Wednesday
FORMATION_DAYS = 182
START_DELAY_DAYS = 7
N_COHORTS = 26
N_DECILES = 10
MAX_GROSS = 2.0
ZERO_TOL = 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        execution = ctx.date + pd.offsets.BDay(1)
        following = execution + pd.offsets.BDay(1)
        is_open = bool(ctx.holdings)

        if following.month not in ACTIVE_MONTHS:
            return {} if is_open else None
        if is_open and ctx.date.day_of_week != REBALANCE_WEEKDAY:
            return None
        return self._target(prices, execution)

    def _target(self, prices: pd.DataFrame, execution: pd.Timestamp) -> dict[str, float]:
        sessions = prices.index
        traded_today = prices.iloc[-1].notna()

        cutoff = execution - pd.Timedelta(days=START_DELAY_DAYS)
        latest = cutoff - pd.Timedelta(days=(cutoff.day_of_week - RANKING_WEEKDAY) % 7)

        total = pd.Series(0.0, index=prices.columns)
        cohorts = 0
        for k in range(N_COHORTS):
            ranking = latest - pd.Timedelta(days=7 * k)
            window_start = ranking - pd.Timedelta(days=FORMATION_DAYS)
            if window_start < sessions[0]:
                continue
            first = sessions.searchsorted(window_start, side="left")
            last = sessions.searchsorted(ranking, side="right") - 1

            formation = prices.iloc[last] / prices.iloc[first] - 1.0
            formation = formation[traded_today & np.isfinite(formation)]
            if len(formation) < N_DECILES:
                continue

            size = len(formation) // N_DECILES
            ranked = formation.sort_index().sort_values(kind="mergesort")
            total.loc[ranked.index[:size]] += 1.0 / size  # losers: long
            total.loc[ranked.index[-size:]] -= 1.0 / size  # winners: short
            cohorts += 1

        if cohorts == 0:
            return {}

        target = total / cohorts
        target = target[target.abs() > ZERO_TOL]
        gross = float(target.abs().sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross * (1.0 - ZERO_TOL))
        return {ticker: float(weight) for ticker, weight in target.items()}
