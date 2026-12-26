"""Post-stress currency rebound in the G10.

Paper: Kohler, M. (2010), "Exchange Rates During Financial Crises", BIS
Quarterly Review, March 2010. https://www.bis.org/publ/qtrpdf/r_qt1003f.htm
(The paper is descriptive; the trading rule is this replication's assumption.)

Rules (meta.json "rules"):
1. Work with the value in US dollars of each of the nine foreign currencies: the
   price of EUR_USD, GBP_USD, AUD_USD and NZD_USD as quoted, and 1 divided by
   the price for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK. Use all daily
   closes available up to the decision date (at most about 700 sessions).
2. Stress gauge V(t): for each currency, the sample standard deviation of its
   last 21 daily log returns (ending on day t) times sqrt(260); V(t) is the
   simple average of these nine volatilities.
3. For every day t that has at least 260 earlier values of V, compute from the
   260 values before t (day t excluded) their 90th percentile (linear
   interpolation) and their median.
4. Replay these days in order, starting calm at the first such day. A calm day
   with V(t) above the 90th percentile starts a stress episode, with onset day
   s = t. It ends on the first later day e on which V(e) is below the median for
   that day; the state is then calm again from e.
5. When an episode ends, find the peak day p, the day with the highest V from s
   to e inclusive (the first one if tied). Each currency's stress return is its
   dollar value at the close of p divided by its value at the close 21 sessions
   before s, minus 1.
6. Rank the nine currencies by stress return. Go long the three lowest and short
   the three highest, each at one third of NAV (gross exposure 2). The other
   three get zero. Break ties by the order of the instrument list.
7. Weights are on foreign-currency value: for the XXX_USD pairs the pair weight
   equals the currency weight; for the USD_XXX pairs it is the negative.
8. Decisions are made on the last session of each week. Hold the basket from the
   most recently ended episode if the replay is calm on the decision date and
   fewer than 130 sessions have passed since its end day e. Return the same
   target weights each week while it is held.
9. Otherwise hold no positions: during a stress episode, when 130 or more
   sessions have passed since the last end day, or when no episode has ended
   within the replayed history.
10. The strategy is expected to be flat much of the time.

Implementation notes
* The whole state machine is recomputed from the price window on every call, so
  no state is kept between calls. The replay therefore starts at the first day
  of the current window that has thresholds; an episode already under way there
  takes that day as its onset.
* At least 282 price rows are needed for the first testable day (21 returns for
  the first V, then 260 earlier values). With fewer, all weights are zero.
* "Sessions since e" is the row of the decision date minus the row of e.
* Ties: one stable ascending ranking in instrument-list order; the first three
  are bought and the last three are sold.
* If the close 21 sessions before s is missing, the earliest close is used.
* Flat periods return explicit zeros.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "EUR_USD",
    "GBP_USD",
    "AUD_USD",
    "NZD_USD",
    "USD_JPY",
    "USD_CHF",
    "USD_CAD",
    "USD_NOK",
    "USD_SEK",
]
VOL_WINDOW = 21
ANNUAL_DAYS = 260
THRESHOLD_WINDOW = 260
ONSET_QUANTILE = 0.90
PRE_ONSET = 21
HOLD_SESSIONS = 130
BASKET = 3
LEG_WEIGHT = 1.0 / 3.0


def _replay(
    gauge: np.ndarray, high: np.ndarray, median: np.ndarray
) -> tuple[bool, tuple[int, int] | None]:
    """Return (in stress on the last day, (onset, end) of the last ended episode)."""
    in_stress = False
    onset = 0
    last_ended = None
    for t in range(len(gauge)):
        if np.isnan(high[t]) or np.isnan(median[t]):
            continue
        if not in_stress:
            if gauge[t] > high[t]:
                in_stress = True
                onset = t
        elif gauge[t] < median[t]:
            in_stress = False
            last_ended = (onset, t)
    return in_stress, last_ended


class Strategy(BaseStrategy):
    universe = PAIRS
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in PAIRS}

        # US-dollar value of one unit of each foreign currency.
        values = pd.DataFrame(
            {
                pair: prices[pair] if pair.endswith("_USD") else 1.0 / prices[pair]
                for pair in PAIRS
            }
        )

        returns = np.log(values).diff()
        vols = returns.rolling(VOL_WINDOW).std() * math.sqrt(ANNUAL_DAYS)
        gauge = vols.mean(axis=1, skipna=False)

        # Thresholds for day t use the 260 values of V before t.
        earlier = gauge.shift(1).rolling(THRESHOLD_WINDOW)
        high = earlier.quantile(ONSET_QUANTILE, interpolation="linear")
        median = earlier.median()

        v = gauge.to_numpy()
        in_stress, episode = _replay(v, high.to_numpy(), median.to_numpy())
        if in_stress or episode is None:
            return flat

        onset, end = episode
        if len(prices) - 1 - end >= HOLD_SESSIONS:
            return flat

        peak = onset + int(np.argmax(v[onset : end + 1]))
        start = max(onset - PRE_ONSET, 0)
        stress_return = (values.iloc[peak] / values.iloc[start] - 1.0).to_numpy()
        if not np.isfinite(stress_return).all():
            return flat

        order = np.argsort(stress_return, kind="stable")
        currency_weight = np.zeros(len(PAIRS))
        currency_weight[order[:BASKET]] = LEG_WEIGHT
        currency_weight[order[-BASKET:]] = -LEG_WEIGHT

        target = dict(flat)
        for pair, weight in zip(PAIRS, currency_weight):
            if weight != 0.0:
                sign = 1.0 if pair.endswith("_USD") else -1.0
                target[pair] = float(sign * weight)
        return target
