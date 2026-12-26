"""Business-cycle phase timing across asset classes.

Paper: Scherer, B. and Apel, M. (2020), "Practical Applications of Business
Cycle-Related Timing of Alternative Risk Premia Strategies", The Journal of
Alternative Investments. doi:10.3905/jai.22.s3.027

Rules (meta.json "rules"):
1. Decide at the last session of each month. The traded assets are SPY, IWM,
   EFA, EEM, VNQ, TLT, IEF, LQD, HYG, TIP, GLD and DBC. All other tickers are
   signals only and always have weight 0.
2. Take month-end values (last close of each calendar month) within the
   available history of five indicators, each oriented so that higher means a
   stronger economy: (1) term spread = ^TNX close minus ^IRX close; (2) credit
   appetite = HYG / IEF; (3) industrial metals against gold = DBB / GLD;
   (4) cyclical against defensive stocks = XLY / XLP; (5) calm markets = minus
   ^VIX.
3. For each indicator and each month-end with 12 month-end values available
   (that month and the 11 before it), compute a z-score: (current value minus
   the mean of the 12) divided by their sample standard deviation. The composite
   for that month-end is the simple average of the five z-scores.
4. Classify each month-end that also has a composite three month-ends earlier
   into one of four phases. Level is positive if the composite is >= 0,
   otherwise negative. Direction is rising if the composite minus its value
   three month-ends earlier is >= 0, otherwise falling. Expansion = positive and
   rising; slowdown = positive and falling; contraction = negative and falling;
   recovery = negative and rising.
5. At the decision month-end t, find all earlier classified month-ends s whose
   phase equals the phase at t. For each such s, take the daily returns of every
   traded asset over the calendar month that follows s (all of these end on or
   before t).
6. If fewer than 3 such months exist, use instead all earlier classified
   month-ends whose composite level (positive or negative) matches that at t. If
   there are still fewer than 3, hold no positions.
7. For each asset, compute the conditional Sharpe ratio from the pooled daily
   returns of those months: mean divided by sample standard deviation, times the
   square root of 252. No risk-free rate is subtracted.
8. Rank the 12 assets by conditional Sharpe ratio. Hold +25% in each of the four
   highest and -25% in each of the four lowest; the middle four get 0. Gross
   exposure is 200% and net exposure is 0. Weights are held until the next
   month-end.

Implementation notes
* lookback = 700 sessions. Composites and phases are recomputed from this window
  on every call. The window's first month may be partial; its last close is the
  true month-end and is used as such.
* Gaps in the signal series are forward-filled before taking month-end values.
* The decision date's close is the current month-end value. (At the engine's one
  forced initial decision, which is not a month-end, the latest close stands in.)
* An indicator whose 12-value standard deviation is 0 gets a z-score of 0.
* "The calendar month that follows s" means the daily returns dated after
  month-end s up to and including the next month-end.
* If the decision month-end cannot be classified, no positions are held.
* Only assets with complete returns over the selected months (and a defined
  Sharpe ratio) are ranked. If fewer than 8 can be ranked, the two legs of four
  cannot be formed and no positions are held.
* Sharpe ties are broken by the order of the instrument list (earlier ranks
  higher).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["SPY", "IWM", "EFA", "EEM", "VNQ", "TLT", "IEF", "LQD", "HYG", "TIP", "GLD", "DBC"]
SIGNAL_ONLY = ["DBB", "XLY", "XLP", "^TNX", "^IRX", "^VIX"]
SIGNAL_INPUTS = ["^TNX", "^IRX", "^VIX", "HYG", "IEF", "DBB", "GLD", "XLY", "XLP"]
Z_MONTHS = 12
DIRECTION_MONTHS = 3
MIN_PHASE_MONTHS = 3
LEG_SIZE = 4
LEG_WEIGHT = 0.25
ANNUALISATION = 252


class Strategy(BaseStrategy):
    universe = TRADED + SIGNAL_ONLY
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        composite = self._composite(prices)
        previous = composite.shift(DIRECTION_MONTHS)
        classified = composite.notna() & previous.notna()
        if not bool(classified.iloc[-1]):
            return {}

        positive = composite >= 0.0
        rising = (composite - previous) >= 0.0
        earlier = classified & (composite.index < composite.index[-1])
        same_level = earlier & (positive == bool(positive.iloc[-1]))
        same_phase = same_level & (rising == bool(rising.iloc[-1]))

        selected = same_phase
        if int(selected.sum()) < MIN_PHASE_MONTHS:
            selected = same_level
        if int(selected.sum()) < MIN_PHASE_MONTHS:
            return {}

        following = composite.index[selected.to_numpy()] + 1
        returns = prices[TRADED].pct_change()
        pooled = returns.loc[returns.index.to_period("M").isin(following)]

        complete = pooled.notna().all()
        std = pooled.std(ddof=1)
        sharpe = pooled.mean() / std * math.sqrt(ANNUALISATION)
        sharpe = sharpe[complete & (std > 0.0)].dropna()
        if len(sharpe) < 2 * LEG_SIZE:
            return {}

        ranked = sharpe.sort_values(ascending=False, kind="stable").index
        target = {ticker: 0.0 for ticker in TRADED}
        for ticker in ranked[:LEG_SIZE]:
            target[ticker] = LEG_WEIGHT
        for ticker in ranked[-LEG_SIZE:]:
            target[ticker] = -LEG_WEIGHT
        return target

    def _composite(self, prices: pd.DataFrame) -> pd.Series:
        """Month-end composite z-score, indexed by calendar month."""
        filled = prices[SIGNAL_INPUTS].ffill()
        month_end = filled.groupby(filled.index.to_period("M")).last()
        indicators = pd.DataFrame(
            {
                "term_spread": month_end["^TNX"] - month_end["^IRX"],
                "credit": month_end["HYG"] / month_end["IEF"],
                "metals_gold": month_end["DBB"] / month_end["GLD"],
                "cyclical_defensive": month_end["XLY"] / month_end["XLP"],
                "calm": -month_end["^VIX"],
            }
        )
        window = indicators.rolling(Z_MONTHS)
        std = window.std(ddof=1)
        z_scores = (indicators - window.mean()) / std
        z_scores = z_scores.mask(std == 0.0, 0.0)
        return z_scores.mean(axis=1, skipna=False)
