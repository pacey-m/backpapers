"""India VIX sentiment timing of Indian equities.

Paper: Shah, A. and Panchal, R. (2026), "Investor Attention, Market Sentiment
and Stock Return Predictability in the Indian Equity Market", Preprints.org.
doi:10.20944/preprints202612.2571.v1

Rules (meta.json "rules"):
1. Decide on the last session of each month.
2. Build a month-end series of India VIX (^INDIAVIX): for each calendar month,
   take the last available close on or before that month's last session.
3. Take the 24 most recent month-end values, including the current one, and
   compute their 2/3 quantile (linear interpolation).
4. If the current month-end India VIX is strictly above that quantile, sentiment
   is very negative: set INDA to -100% of NAV (short).
5. Otherwise set INDA to +100% of NAV (long).
6. ^INDIAVIX always has zero weight; it is only a signal.
7. If fewer than 24 month-end values exist, or the current month has no India
   VIX close at all, hold no position (INDA weight 0).
8. The position is expected to be short roughly a third of the time and long
   otherwise.

Implementation notes
* Missing India VIX values are dropped before grouping by calendar month, so a
  month with no observation is skipped and nothing is carried into it here. The
  last 24 available monthly values are used.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close of that month stands in for the
  current month-end value.
* Rule 8 describes the expected outcome and imposes no constraint on positions.
* lookback = 550 sessions (about 26 months) covers 24 month-ends with a margin.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "INDA"
SIGNAL = "^INDIAVIX"
MONTHS = 24
QUANTILE = 2.0 / 3.0
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["INDA", "^INDIAVIX"]
    rebalance = "M"
    lookback = 550

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        vix = prices[SIGNAL].dropna()
        month_end = vix.groupby(vix.index.to_period("M")).last()
        if len(month_end) < MONTHS or month_end.index[-1] != ctx.date.to_period("M"):
            return {TRADED: 0.0}

        recent = month_end.iloc[-MONTHS:].to_numpy(dtype=float)
        threshold = float(np.quantile(recent, QUANTILE))
        current = float(recent[-1])
        return {TRADED: SHORT_WEIGHT if current > threshold else LONG_WEIGHT}
