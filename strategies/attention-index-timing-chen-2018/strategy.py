"""Price-based investor attention index market timing.

Paper: Chen, J., Tang, G., Yao, J. and Zhou, G. (2018), "Investor Attention and
Stock Returns", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109021000090

Rules (meta.json "rules"):
1. Decide on the last session of each month using SPY adjusted daily closes
   (at most about 500 sessions of history are used).
2. Compute three price-based attention proxies on the decision date.
   (a) Extreme-return proxy: the number of days in the last 21 sessions with an
   absolute daily return above 1.5%. (b) Absolute past-month return:
   abs(close/close 21 sessions ago - 1). (c) Nearness to the 52-week high:
   close divided by the maximum close of the last 252 sessions.
3. Evaluate each proxy at every session over the previous 250 sessions plus the
   decision date, and standardise the current value as a z-score against those
   values. Average the three z-scores with equal weights to get the attention
   index.
4. If the index is above 0 (high attention), the target weight in SPY is -1.0
   (short). Otherwise the target weight is +1.0 (long).
5. Hold until the next month-end decision. Expect to be short roughly 40-50% of
   the time.
6. No leverage beyond 1x gross and no other assets.

Implementation notes
* "The last 252 sessions" for the 52-week high includes the current session,
  so proxy (c) is at most 1.
* Each z-score uses the 251 proxy values (previous 250 sessions plus the
  decision date), with the sample standard deviation (ddof=1, pandas default).
* lookback = 502: the earliest of the 251 proxy values needs 252 closes of its
  own, so 251 + 251 = 502 rows cover every proxy value.
* A proxy whose standard deviation over the window is zero (or whose window is
  incomplete) gets a z-score of 0, so it adds nothing to the index; an index of
  exactly 0 means long (rule 4, "otherwise").
* The engine's forced first decision (not a month-end) uses the latest close as
  the decision date's close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
RET_WINDOW = 21
EXTREME_CUTOFF = 0.015
HIGH_WINDOW = 252
Z_WINDOW = 251
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


def _zscore_last(series: pd.Series) -> float:
    window = series.iloc[-Z_WINDOW:]
    if len(window) < Z_WINDOW or window.isna().any():
        return 0.0
    std = float(window.std())
    if not math.isfinite(std) or std <= 0.0:
        return 0.0
    z = (float(window.iloc[-1]) - float(window.mean())) / std
    return z if math.isfinite(z) else 0.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 502

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER]
        daily = close.pct_change()

        extreme_flags = (daily.abs() > EXTREME_CUTOFF).astype(float).where(daily.notna())
        extreme = extreme_flags.rolling(RET_WINDOW).sum()
        abs_month = (close / close.shift(RET_WINDOW) - 1.0).abs()
        near_high = close / close.rolling(HIGH_WINDOW).max()

        index = (_zscore_last(extreme) + _zscore_last(abs_month) + _zscore_last(near_high)) / 3.0
        return {TICKER: SHORT_WEIGHT if index > 0.0 else LONG_WEIGHT}
