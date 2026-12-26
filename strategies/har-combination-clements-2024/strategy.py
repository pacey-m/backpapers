"""Volatility timing with an equal-weight HAR forecast.

Paper: Clements, A. E. and Vasnev, A. L. (2024), "Forecast combination puzzle in
the HAR model", Journal of Forecasting. doi:10.1002/for.3029

Rules (meta.json "rules"):
1. Universe: DIA, EFA, EEM, TLT, GLD, USO and FXE. Use 5-minute regular-hours
   bars. Decide once a day, one minute before the close ("close-1"), so that
   orders fill at the close.
2. For each ETF and each session, compute the realized variance as the sum of:
   the squared log return from the previous session's last bar close to this
   session's first bar open (overnight part); the squared log return from the
   first bar's open to its close; and the squared log returns between
   consecutive 5-minute bar closes within the session.
3. For the current session, use only the bars already completed at the decision
   time. Earlier sessions use all their bars.
4. Daily predictor: the current session's realized variance. Weekly predictor:
   the mean realized variance of the last 5 sessions, including the current one.
   Monthly predictor: the mean realized variance of the last 22 sessions,
   including the current one.
5. Forecast variance for the next session = (daily + weekly + monthly) / 3, with
   no estimated coefficients. Forecast annualised volatility = square root of
   (252 x forecast variance).
6. Each ETF has a slice of 1/7. Its target weight is (1/7) x
   min(2, 0.10 / forecast annualised volatility), that is, a 10% volatility
   target per asset with leverage capped at 2 within the slice. All positions
   are long.
7. If an ETF has fewer than 22 sessions of realized variance, or its forecast is
   zero or missing, its weight is 0. Weights are not rescaled to fill unused
   slices; uninvested capital stays in cash. The total of the weights therefore
   never exceeds 2.
8. Rebalance to the new target weights every session. The strategy is never
   short and is normally always invested; only the size of each position changes.

Implementation notes
* The engine passes only completed bars, so at "close-1" the last 5-minute bar of
  the current session is left out (rule 3).
* A session with no bars for an ETF is skipped: the last 22 sessions that have
  data are used, and the "previous session" is the previous one with data.
* If an ETF has no bars in the current session, its position is left unchanged
  (None), as the extraction notes specify.
* The oldest session in the window has no previous close (and may be cut off), so
  it only supplies the close for the next session's overnight return.
* lookback = 1950 five-minute bars (25 full sessions): 22 sessions of realized
  variance, one earlier close, and a small margin for missing bars.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WEEK = 5
MONTH = 22
SESSIONS_PER_YEAR = 252
TARGET_VOL = 0.10
MAX_SLICE_LEVERAGE = 2.0
N_SLICES = 7
BARS_PER_SESSION = 78


class Strategy(BaseStrategy):
    universe = ["DIA", "EFA", "EEM", "TLT", "GLD", "USO", "FXE"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "5Min"
    fields = ["open", "close"]
    lookback = 25 * BARS_PER_SESSION

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        target: dict[str, float | None] = {}
        for ticker in self.universe:
            bars = pd.DataFrame(
                {"open": prices["open"][ticker], "close": prices["close"][ticker]}
            ).dropna()
            if bars.empty or bars.index[-1].date() != ctx.date.date():
                target[ticker] = None
                continue
            target[ticker] = self._target_weight(bars)
        return target

    def _target_weight(self, bars: pd.DataFrame) -> float:
        session = bars.index.normalize()
        first_bar = ~session.duplicated()

        log_open = np.log(bars["open"])
        log_close = np.log(bars["close"])
        prev_close = log_close.shift(1)

        # Within a session: close-to-close. First bar: overnight plus open-to-close.
        close_to_close = (log_close - prev_close) ** 2
        opening = (log_open - prev_close) ** 2 + (log_close - log_open) ** 2
        squared = close_to_close.mask(first_bar, opening)

        # Drop the oldest session: it has no previous close.
        realised = squared.groupby(session).sum().iloc[1:]
        if len(realised) < MONTH:
            return 0.0

        daily = float(realised.iloc[-1])
        weekly = float(realised.iloc[-WEEK:].mean())
        monthly = float(realised.iloc[-MONTH:].mean())
        forecast = (daily + weekly + monthly) / 3.0
        if not math.isfinite(forecast) or forecast <= 0.0:
            return 0.0

        vol = math.sqrt(SESSIONS_PER_YEAR * forecast)
        return min(MAX_SLICE_LEVERAGE, TARGET_VOL / vol) / N_SLICES
