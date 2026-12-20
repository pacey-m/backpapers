"""Weekly range overreaction contrarian on G10 FX pairs.

Paper: Caporale, G. M., Gil-Alana, L. A. and Plastun, A. (2018), "Long-term
price overreactions: are markets inefficient?", Journal of Economics and
Finance 43, 657-680. doi:10.1007/s12197-018-9464-8

Rules (meta.json "rules"):
1. Decide on the last weekday session of each week (weekly rebalance). Use
   daily closes only.
2. For each pair, compute the range of each week as (highest daily close in the
   week - lowest daily close in the week) / lowest daily close. This
   approximates the paper's high-low range.
3. Baseline: the mean and the (population) standard deviation of the weekly
   ranges of the 30 weeks preceding the current week.
4. Overreaction: the current week's range is greater than the baseline mean +
   1 standard deviation.
5. Direction of the week: the sign of (this week's last close / previous
   week's last close - 1).
6. If a pair shows an overreaction, take the opposite position for the next
   week: short the pair after an up week, long it after a down week. Weight 0.2
   of NAV per signalled pair (maximum gross exposure 2.0 with all ten pairs).
7. Pairs without a signal get weight 0. Every position is closed or replaced at
   the next weekly decision date (one-week holding period). No take-profit or
   stop is used.
8. Expect a position in roughly 16-20% of pair-weeks, so the portfolio is often
   mostly flat.

Implementation notes
* Weeks are calendar weeks (Monday to Sunday), keyed by the date of the week's
  Monday; the forex calendar has one session per weekday, so a full week has
  five closes. The decision date's week is the "current week".
* The first week in the window may be cut off by the lookback, so it is
  dropped. At least 31 weeks (30 baseline weeks + the current one) must remain;
  otherwise no signal. lookback = 200 weekdays (about 40 weeks) is ample.
* The engine's forced initial decision may fall mid-week; there the current
  (partial) week is used as it stands (simplest reading).
* A zero weekly change (no direction) or a non-finite value gives no position.
* Every decision returns a full set of weights, so last week's positions are
  closed or replaced (one-week holding period).
* Weekly aggregates are computed with numpy (reduceat) for speed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BASELINE_WEEKS = 30
N_SIGMA = 1.0
WEIGHT = 0.2


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "USD_CHF",
        "AUD_USD",
        "USD_JPY",
        "USD_CAD",
        "GBP_JPY",
        "GBP_USD",
        "EUR_JPY",
        "GBP_CHF",
        "EUR_GBP",
    ]
    rebalance = "W"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < 2:
            return out

        idx = pd.DatetimeIndex(prices.index)
        if idx.tz is not None:
            idx = idx.tz_localize(None)
        days = idx.values.astype("datetime64[D]").astype(np.int64)
        week_key = days - np.asarray(idx.day_of_week, dtype=np.int64)

        arr = prices[self.universe].to_numpy(dtype=float)
        starts = np.flatnonzero(np.r_[True, week_key[1:] != week_key[:-1]])
        ends = np.r_[starts[1:] - 1, len(arr) - 1]

        hi = np.maximum.reduceat(arr, starts, axis=0)
        lo = np.minimum.reduceat(arr, starts, axis=0)
        last = arr[ends]
        with np.errstate(divide="ignore", invalid="ignore"):
            week_range = ((hi - lo) / lo)[1:]
        last = last[1:]
        if week_range.shape[0] < BASELINE_WEEKS + 1:
            return out

        current = week_range[-1]
        base = week_range[-(BASELINE_WEEKS + 1):-1]
        mean = base.mean(axis=0)
        std = base.std(axis=0, ddof=0)
        with np.errstate(divide="ignore", invalid="ignore"):
            change = last[-1] / last[-2] - 1.0

        for i, t in enumerate(self.universe):
            c, m, s, ch = current[i], mean[i], std[i], change[i]
            if not (np.isfinite(c) and np.isfinite(m) and np.isfinite(s) and np.isfinite(ch)):
                continue
            if c > m + N_SIGMA * s and ch != 0.0:
                out[t] = -WEIGHT if ch > 0.0 else WEIGHT
        return out
