"""Momentum 50 (BSE 500 construction), applied to S&P 500 members.

Paper: Joshi Ajay (2026), "Nifty500 Momentum 50 versus BSE 500 Momentum 50 - a
comparative study", Zenodo. doi:10.5281/zenodo.25487788

Rules (meta.json "rules"):
1. Universe and timing: the candidates are the S&P 500 members on the decision
   date, and the portfolio holds 50 of them. Reviews take place at the last
   session of March, June, September and December, with trades at the next
   session's close. In all other months return no change. The first portfolio is
   formed at the first month-end decision of the backtest, whatever the month
   (our choice).
2. Momentum value: for each member, take the price return over the 12 months from
   the month-end close 13 months before the decision to the month-end close 1
   month before it, so the most recent month is skipped (our choice). Divide it
   by the sample standard deviation of the daily simple price returns over that
   same window. Members without a complete price history over the window are
   excluded (our choice).
3. Standardisation and score: convert the momentum values of all eligible members
   into cross-sectional z-scores and limit them to the range -3 to +3 (our
   choice). The momentum score is 1 + z if z is zero or positive, and
   1 / (1 - z) if z is negative (our choice). Rank members by score, highest
   first.
4. Selection with rank buffer: first include every member ranked in the top 30.
   Then keep currently held stocks ranked 31 to 70, best rank first, until there
   are 50 names. If places remain, fill them with the highest-ranked members not
   yet selected.
5. Weighting: weight the 50 selected stocks in proportion to their momentum score
   (market capitalisation is not available), so that the weights sum to 100% of
   NAV. Cap each stock at 4% at the review, passing the excess to the uncapped
   stocks in proportion to their scores and repeating until none exceeds 4%.
   Weights then drift until the next review.
6. Long only: hold the selected stocks with no short position, no index hedge and
   no market timing. The parent index is only a yardstick for performance and is
   not traded. The portfolio is always invested.

Implementation notes
* A month-end close is the close of the last session of a calendar month. With
  the decision in month M, the window runs from the month-end of M-13 to that of
  M-1. Daily returns are those after the M-13 close up to and including the M-1
  close. Missing prices are not filled.
* A stock is eligible if it has every price in the window, a price on the
  decision date and a positive standard deviation of daily returns.
* The cross-sectional z-score uses the sample standard deviation. Ties in score
  are broken by ticker name.
* The first portfolio is formed on the first call with no holdings (this includes
  the engine's forced initial decision, which is not a month-end).
* Incumbents are stocks with a positive current weight that are still members and
  eligible.
* If fewer than 50 stocks are eligible, those available are held under the 4% cap
  and any remainder stays in cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

REVIEW_MONTHS = (3, 6, 9, 12)
START_MONTHS_BACK = 13
END_MONTHS_BACK = 1
Z_LIMIT = 3.0
HOLDINGS = 50
AUTO_RANK = 30
BUFFER_RANK = 70
MAX_WEIGHT = 0.04


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        review = ctx.is_month_end and ctx.date.month in REVIEW_MONTHS
        if ctx.holdings and not review:
            return None

        months = prices.index.to_period("M")
        current = ctx.date.to_period("M")
        start_days = prices.index[months == current - START_MONTHS_BACK]
        end_days = prices.index[months == current - END_MONTHS_BACK]
        if len(start_days) == 0 or len(end_days) == 0:
            return None

        score = self._scores(prices, start_days[-1], end_days[-1])
        ranked = list(score.sort_index().sort_values(ascending=False, kind="stable").index)
        selected = self._select(ranked, ctx)
        return self._capped_weights(score.loc[selected])

    def _scores(self, prices: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> pd.Series:
        window = prices.loc[start:end]
        complete = window.notna().all() & prices.iloc[-1].notna()
        window = window.loc[:, complete]

        daily = (window / window.shift(1) - 1.0).iloc[1:]
        vol = daily.std(ddof=1)
        momentum = (window.iloc[-1] / window.iloc[0] - 1.0) / vol
        momentum = momentum[(vol > 0.0) & np.isfinite(momentum)]

        spread = momentum.std(ddof=1)
        if spread > 0.0:
            z = ((momentum - momentum.mean()) / spread).clip(-Z_LIMIT, Z_LIMIT)
        else:
            z = momentum * 0.0
        values = np.where(z >= 0.0, 1.0 + z, 1.0 / (1.0 - np.minimum(z, 0.0)))
        return pd.Series(values, index=z.index, dtype=float)

    def _select(self, ranked: list[str], ctx: Context) -> list[str]:
        held = {ticker for ticker, weight in ctx.holdings.items() if weight > 0.0}
        selected = ranked[:AUTO_RANK]
        kept = [ticker for ticker in ranked[AUTO_RANK:BUFFER_RANK] if ticker in held]
        selected = selected + kept[:HOLDINGS - len(selected)]
        chosen = set(selected)
        rest = [ticker for ticker in ranked if ticker not in chosen]
        return selected + rest[:HOLDINGS - len(selected)]

    def _capped_weights(self, score: pd.Series) -> dict[str, float]:
        weights = pd.Series(MAX_WEIGHT, index=score.index, dtype=float)
        capped = pd.Series(False, index=score.index)
        while not capped.all():
            free = score[~capped]
            budget = 1.0 - MAX_WEIGHT * int(capped.sum())
            share = free / free.sum() * budget
            over = share > MAX_WEIGHT + 1e-12
            if not over.any():
                weights.loc[share.index] = share
                break
            capped.loc[share.index[over]] = True
        return {ticker: float(min(weight, MAX_WEIGHT)) for ticker, weight in weights.items()}
