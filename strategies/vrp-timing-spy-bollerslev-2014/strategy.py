"""Global equity timing with the variance risk premium.

Paper: Bollerslev, T., Marrone, J., Xu, L. and Zhou, H. (2014), "Stock Return
Predictability and Variance Risk Premia: Statistical Inference and
International Evidence", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109014000453

Rules (meta.json "rules"):
1. Trade eight country equity ETFs: SPY, EWQ, EWG, EWJ, EWL, EWU, EWN and EWK.
   Decide at the last session of each month. ^VIX and ^GSPC are signals only and
   always have zero weight.
2. For each calendar month compute the variance risk premium in monthly
   percentage-squared units. It is the month-end ^VIX close squared divided by
   12, minus 10,000 times the sum of squared daily log returns of ^GSPC over the
   sessions of that month (the first return of a month is measured from the
   previous month's last close).
3. Use this US premium as the common "global" signal for all eight markets, in
   place of the paper's market-capitalisation-weighted average of national
   premia.
4. At each month-end m, set the signal s(m) to 1 if the premium of month m is
   strictly above the median of the 24 month-end premia ending with m (month m
   included), and to 0 otherwise.
5. Hold each month's signal for four months. Total exposure E is the average of
   s(m), s(m-1), s(m-2) and s(m-3), so it is 0, 0.25, 0.5, 0.75 or 1.
6. Give each of the eight ETFs a weight of E/8 and leave the rest in cash. Never
   short or lever.

Implementation notes
* The first calendar month in the window is discarded, because it may be
  incomplete and its realised variance truncated.
* The month-end ^VIX close is the last available close in the month, which also
  covers an isolated missing value.
* Four signals with 24-month medians need 27 monthly premia. If fewer are
  available, or any of them is missing, all weights are zero.
* The engine's one forced initial decision is not a month-end. There the
  unfinished month is ignored and m is the last completed month.
* An ETF with no price on the decision date gets no weight, so its E/8 slice
  stays in cash.
* lookback = 620 sessions holds the 27 premia plus the discarded first month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["SPY", "EWQ", "EWG", "EWJ", "EWL", "EWU", "EWN", "EWK"]
VIX = "^VIX"
INDEX = "^GSPC"
MEDIAN_MONTHS = 24
HOLD_MONTHS = 4
NEEDED_MONTHS = MEDIAN_MONTHS + HOLD_MONTHS - 1


class Strategy(BaseStrategy):
    universe = ETFS + [VIX, INDEX]
    rebalance = "M"
    lookback = 620

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in ETFS}

        log_ret = np.log(prices[INDEX].dropna()).diff()
        realised = (log_ret ** 2).groupby(log_ret.index.to_period("M")).sum(min_count=1)
        vix = prices[VIX].groupby(prices.index.to_period("M")).last()
        premium = (vix ** 2 / 12.0 - 10000.0 * realised).iloc[1:]
        if not ctx.is_month_end:
            premium = premium[premium.index < ctx.date.to_period("M")]

        recent = premium.iloc[-NEEDED_MONTHS:]
        if len(recent) < NEEDED_MONTHS or recent.isna().any():
            return cash

        median = recent.rolling(MEDIAN_MONTHS).median()
        signals = recent.iloc[-HOLD_MONTHS:] > median.iloc[-HOLD_MONTHS:]
        slice_weight = float(signals.mean()) / len(ETFS)

        close = prices.iloc[-1]
        return {t: (slice_weight if pd.notna(close[t]) else 0.0) for t in ETFS}
