"""Volatility-targeted stock momentum with an implied-realized volatility gap cut.

Paper: 孫浩陽 (2026), "Predicting Momentum Crashes: Option-Implied Risk, Market
States, and Explainable Machine Learning for Dynamic Risk Management",
Advances in Economics and Management Research 18, 886-897.
doi:10.56028/aemr.18.1.886-897.2026

Rules (meta.json "rules"):
1. Decide at the last session of each month. Month-end prices are the adjusted
   closes on the last session of each calendar month.
2. Momentum score for a formation month-end f: for each S&P 500 member on the
   decision date with valid prices, the close at month-end f-1 divided by the
   close at month-end f-12, minus 1 (the latest month is skipped).
3. For formation month-end f, winners are the top 10% of scored stocks and
   losers the bottom 10% (number in each group = floor of 10% of scored stocks),
   equally weighted within each group.
4. Daily momentum return: on each session, the mean daily return of the winners
   minus the mean daily return of the losers, using the groups formed at the
   most recent month-end strictly before that session.
5. Momentum volatility: the standard deviation of the last 21 daily momentum
   returns up to and including the decision date, times sqrt(252).
6. Base exposure E = min(1.0, 0.10 / momentum volatility), where 0.10 is the
   annual volatility target.
7. Volatility gap on each session: VIX close / 100 minus the standard deviation
   of the last 21 daily returns of the S&P 500 index (^GSPC) times sqrt(252).
8. If the gap on the decision date is strictly above the 80th percentile of the
   daily gaps of the last 504 sessions (including the decision date; use all
   available if fewer, but at least 252), multiply E by 0.5.
9. Hold each winner (groups formed at the decision date) at weight
   +E / number of winners and each loser at weight -E / number of losers, so
   gross exposure is 2E and at most 2. ^GSPC and ^VIX always have weight 0.
10. Weights are held until the next month-end. Uninvested capital earns nothing.

Implementation notes
* lookback = 500 sessions, about the most an index universe supports. That
  gives at most 479 daily gaps, so rule 8 uses "all available" rather than a
  full 504.
* The stock universe for every formation month-end is the set of members on the
  decision date. A stock is scored if it has both closes of rule 2.
* The engine's one forced initial decision is not a month-end; there the
  decision date stands in for the current month-end.
* Stock returns are not forward-filled; missing returns are skipped when
  averaging a group. Index returns use the sessions where ^GSPC has a value.
  ^VIX is forward-filled by at most 5 sessions.
* Standard deviations are sample standard deviations (ddof=1). Score ties are
  broken by ticker.
* If momentum volatility cannot be computed or is zero, nothing is held. With
  fewer than 252 gap observations, or no gap on the decision date, no cut is
  applied.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

INDEX_TICKER = "^GSPC"
VIX_TICKER = "^VIX"
FORMATION_MONTHS = 12
SKIP_MONTHS = 1
GROUP_DIVISOR = 10          # top and bottom 10%
VOL_WINDOW = 21
ANNUALISATION = 252.0
TARGET_VOL = 0.10
MAX_EXPOSURE = 1.0
GAP_WINDOW = 504
GAP_MIN_OBS = 252
GAP_QUANTILE = 0.80
GAP_CUT = 0.5
VIX_FILL_LIMIT = 5


def _groups(month_end: pd.DataFrame, f: int) -> tuple[list[str], list[str]] | None:
    """Winners and losers formed at month-end row ``f``, or None if impossible."""
    if f < FORMATION_MONTHS:
        return None
    scores = month_end.iloc[f - SKIP_MONTHS] / month_end.iloc[f - FORMATION_MONTHS] - 1.0
    scores = scores[np.isfinite(scores)].sort_index().sort_values(kind="stable")
    count = len(scores) // GROUP_DIVISOR
    if count == 0:
        return None
    return list(scores.index[-count:]), list(scores.index[:count])


def _gap_is_high(prices: pd.DataFrame) -> bool:
    """True if the decision date's VIX-minus-realised gap is above its percentile."""
    index_close = prices[INDEX_TICKER].dropna()
    index_return = index_close / index_close.shift(1) - 1.0
    realised = index_return.rolling(VOL_WINDOW).std(ddof=1) * math.sqrt(ANNUALISATION)
    implied = prices[VIX_TICKER].ffill(limit=VIX_FILL_LIMIT) / 100.0
    gap = implied - realised.reindex(prices.index)

    latest = float(gap.iloc[-1])
    history = gap.iloc[-GAP_WINDOW:].dropna()
    if not math.isfinite(latest) or len(history) < GAP_MIN_OBS:
        return False
    return latest > float(history.quantile(GAP_QUANTILE))


class Strategy(BaseStrategy):
    universe = ["SP500", "^GSPC", "^VIX"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) <= VOL_WINDOW:
            return {}
        stocks = prices.drop(columns=[INDEX_TICKER, VIX_TICKER])

        periods = prices.index.to_period("M")
        is_month_last = ~periods.duplicated(keep="last")
        month_end = stocks.loc[is_month_last]
        row_month = periods[is_month_last].get_indexer(periods)

        # Daily momentum returns: each session uses the previous month-end's groups.
        recent = (stocks / stocks.shift(1) - 1.0).iloc[-VOL_WINDOW:]
        formed_at = row_month[-VOL_WINDOW:] - 1
        momentum = np.full(VOL_WINDOW, np.nan)
        for f in np.unique(formed_at):
            groups = _groups(month_end, int(f))
            if groups is None:
                return {}
            winners, losers = groups
            rows = formed_at == f
            block = recent.iloc[rows]
            spread = block[winners].mean(axis=1) - block[losers].mean(axis=1)
            momentum[rows] = spread.to_numpy()

        momentum_vol = float(np.std(momentum, ddof=1)) * math.sqrt(ANNUALISATION)
        if not math.isfinite(momentum_vol) or momentum_vol <= 0.0:
            return {}

        exposure = min(MAX_EXPOSURE, TARGET_VOL / momentum_vol)
        if _gap_is_high(prices):
            exposure *= GAP_CUT

        # Holdings: groups formed at the decision date.
        current = _groups(month_end, int(row_month[-1]))
        if current is None:
            return {}
        winners, losers = current
        target = {ticker: float(exposure / len(winners)) for ticker in winners}
        target.update({ticker: float(-exposure / len(losers)) for ticker in losers})
        return target
