"""Weekly 6x6 price momentum, winners minus losers (Australian study).

Paper: Phua, V., Chan, H., Faff, R. W. and Hudson, R. S. (2010), "The influence
of time, seasonality and market state on momentum: insights from the Australian
stock market", Applied Financial Economics 20(20), 1547-1563.
doi:10.1080/09603107.2010.510463

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on the decision date (in place of the paper's
   ASX-listed shares).
2. Act once a week, on Wednesday's close (if Wednesday is not a session, on the
   first later session of that week; our choice). On every other day return
   'no change'. Let W be the Wednesday of the current week.
3. There are 26 weekly cohorts, with ranking dates t = W minus 7k calendar days
   for k = 1 to 26. For each cohort and stock, the formation return is
   P(t) / P(t - 182 calendar days) - 1. P(t) is the last close on or before t,
   and P(t - 182) is the first close on or after that day.
4. Filters for each cohort: drop a stock with P(t) below 0.50, or with no close
   within 5 calendar days of t - 182 (on or after it), of t (on or before it),
   or of t + 7 (on or before it).
5. In each cohort, sort the eligible stocks by formation return into deciles.
   Winners are the top n and losers the bottom n, with
   n = floor(number of eligible stocks / 10) (our choice of rounding).
6. At entry each cohort is equal-weighted: +1/n of the cohort's capital in each
   winner and -1/n in each loser, so it starts 100% long and 100% short.
7. A week separates ranking and trading: the newest cohort (k = 1) is ranked on
   prices of one week before the decision date and enters at the next session's
   close. The entry close of cohort k is therefore the first close after the
   Wednesday W minus 7(k - 1) days, or, if that Wednesday was not a session, the
   first close after the session on which that week's decision was taken.
8. Each cohort is bought and held, never re-equalised. A position's size is +1/n
   (winner) or -1/n (loser) times its growth factor g = latest close / entry
   close, so weights drift with prices since entry. For the newest cohort
   (k = 1), which has not traded yet, g = 1.
9. Each cohort is held for 26 weeks and each gets one twenty-sixth of the
   capital at entry. A stock's target weight is the sum of its drifted positions
   in the cohorts k = 1 to 26, divided by 26. The cohort that reaches k = 27 is
   closed and a new one opened. If the sum of absolute target weights exceeds 2,
   multiply all weights by 2 divided by that sum (our choice, to meet the
   exposure limit).
10. Only stocks that are members on the decision date and have a close within
    the last 5 calendar days can be held. Each cohort's ranking, n and deciles
    are computed among the current members that pass the filters. A stock that
    has left the index or stopped trading therefore gets zero weight.

Implementation notes
* All offsets are calendar days on the price index, not session counts.
* A decision day is a session on Wednesday or later whose previous session is
  before this week's Wednesday. Any other day, including the engine's forced
  initial decision if it is not such a day, returns None.
* Ties in the formation return are broken by ticker: stocks are ordered by
  ticker before a stable sort, losers are the first n and winners the last n.
* For k >= 2 the entry close is the close on the session after that week's
  decision session (the stock's next available close if it is missing). The
  latest close is the stock's last close up to the decision date.
* A cohort's legs are not re-normalised after drift. The gross cap applies only
  to the final netted weights, with a tiny margin against rounding.
* lookback = 280 sessions covers the oldest formation start, W - 364 days.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEDNESDAY = 2
COHORTS = 26
FORMATION_DAYS = 182
STALE_DAYS = 5
MIN_PRICE = 0.50
DECILES = 10
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < 2:
            return None
        date = prices.index[-1]
        wednesday = date - pd.Timedelta(days=int(date.day_of_week) - WEDNESDAY)
        if date.day_of_week < WEDNESDAY or prices.index[-2] >= wednesday:
            return None

        stale = pd.Timedelta(days=STALE_DAYS)
        recent = prices.loc[date - stale:date].notna().any()
        names = sorted(recent[recent].index)
        panel = prices.loc[:, names]
        latest = panel.ffill().iloc[-1]
        next_close = panel.bfill()
        total = pd.Series(0.0, index=panel.columns)

        for k in range(1, COHORTS + 1):
            rank_date = wednesday - pd.Timedelta(days=7 * k)
            start_date = rank_date - pd.Timedelta(days=FORMATION_DAYS)
            week_later = rank_date + pd.Timedelta(days=7)
            at_rank = panel.loc[rank_date - stale:rank_date]
            at_start = panel.loc[start_date:start_date + stale]
            after = panel.loc[week_later - stale:week_later]
            if at_rank.empty or at_start.empty or after.empty:
                continue

            end_price = at_rank.ffill().iloc[-1]
            start_price = at_start.bfill().iloc[0]
            eligible = (
                end_price.notna()
                & start_price.notna()
                & (end_price >= MIN_PRICE)
                & after.notna().any()
            )
            formation = end_price[eligible] / start_price[eligible] - 1.0
            ranked = formation.sort_values(kind="stable")
            n = len(ranked) // DECILES
            if n == 0:
                continue
            losers = ranked.index[:n]
            winners = ranked.index[-n:]

            if k == 1:
                growth = pd.Series(1.0, index=panel.columns)
            else:
                entry_week = wednesday - pd.Timedelta(days=7 * (k - 1))
                decision_row = int(panel.index.searchsorted(entry_week, side="left"))
                entry = next_close.iloc[decision_row + 1]
                growth = (latest / entry).fillna(1.0)

            total.loc[winners] += growth.loc[winners] / n
            total.loc[losers] -= growth.loc[losers] / n

        target = total / COHORTS
        gross = float(target.abs().sum())
        limit = MAX_GROSS * (1.0 - ROUNDING_MARGIN)
        if gross > limit:
            target = target * (limit / gross)
        return {t: float(w) for t, w in target.items() if w != 0.0}
