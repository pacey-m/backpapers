"""SSA seasonal forecast: short the weakest commodity future.

Paper: Kosch, R. and Forsberg, R. (2026), "Seasonal Trading in Commodity Futures:
Evidence from Regression and Singular Spectrum Signals". arXiv:2609.12227

Rules (meta.json "rules"):
1. The universe is 15 commodity futures (CJ=F, KT=F, CL=F, HG=F, TT=F, GC=F,
   HE=F, HO=F, LE=F, NG=F, YO=F, SI=F, ZC=F, ZS=F, ZW=F). Signals are computed
   and positions reset on the last session of each month.
2. For each market and calendar month, the simple monthly return is the close of
   the month's last session divided by the open of its first session, minus 1,
   and the estimation series is the log of 1 plus that return. If the first
   session has no valid open, use the previous session's close instead.
3. The estimation window is the latest 120 monthly log returns, including the
   month just ending, used raw: no volatility normalisation and no demeaning.
   No position is taken until all 15 markets have a full 120-month window.
4. SSA step, separately per market: build the 36 x 85 Hankel trajectory matrix of
   the 120 returns. Take its singular value decomposition, keep the 12
   components with the largest singular values, and diagonal-average their sum
   to get a reconstructed series of 120 values.
5. Recurrent one-step forecast: for each of the 12 retained left singular vectors
   U_i, let p_i be its last element, and v2 the sum of p_i squared. The
   coefficient vector R is the sum of p_i times the first 35 elements of U_i,
   divided by (1 - v2). The forecast is the dot product of R with the last 35
   values of the reconstructed series, oldest first. A market whose forecast is
   not finite is not ranked.
6. Rank the markets by forecast and short the one with the lowest, at a weight of
   -1.0. Do this even if that forecast is positive. All other weights are 0.
7. Hold the position for one month. At each month-end, reset the weight to -1.0
   in the newly selected market, even if it is the same one as before.

Implementation notes
* expanding = True so that the month before the window is available and the first
  month is never cut off by a rolling window. Only the latest 120 months are used.
  lookback = 2520 sessions is about 120 months.
* An open that is NaN or not positive is missing. The "previous session's close"
  is the last available close before the month's first session.
* A month with no price for a market after its first price is a zero return.
* A market's first month counts only if its data start at the beginning of that
  month, read as a first price on or before day 4 (the latest possible date of
  a month's first NYSE session), and if that month has a usable opening price.
* If 1 - v2 is below 1e-8 the forecast is not finite. A non-positive price ratio
  also makes the forecast not finite. Ties are broken by universe order.
* The engine's one forced initial decision is usually not a month-end. There the
  unfinished month is dropped, so the selection is that of the last month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_MONTHS = 120
EMBEDDING = 36
COMPONENTS = 12
MIN_DENOMINATOR = 1e-8
FIRST_SESSION_MAX_DAY = 4
SHORT_WEIGHT = -1.0

# Position of each return in the 36 x 85 Hankel trajectory matrix.
HANKEL_INDEX = np.arange(EMBEDDING)[:, None] + np.arange(WINDOW_MONTHS - EMBEDDING + 1)[None, :]


def ssa_forecast(series: np.ndarray) -> float:
    """One-step recurrent SSA forecast of a series of WINDOW_MONTHS values."""
    if not np.isfinite(series).all():
        return float("nan")
    u, s, vt = np.linalg.svd(series[HANKEL_INDEX], full_matrices=False)
    u = u[:, :COMPONENTS]
    low_rank = (u * s[:COMPONENTS]) @ vt[:COMPONENTS, :]

    positions = HANKEL_INDEX.ravel()
    totals = np.bincount(positions, weights=low_rank.ravel(), minlength=WINDOW_MONTHS)
    counts = np.bincount(positions, minlength=WINDOW_MONTHS)
    reconstructed = totals / counts

    last = u[-1, :]
    denominator = 1.0 - float(np.sum(last ** 2))
    if denominator < MIN_DENOMINATOR:
        return float("nan")
    coefficients = (u[:-1, :] @ last) / denominator
    return float(coefficients @ reconstructed[-(EMBEDDING - 1):])


class Strategy(BaseStrategy):
    universe = [
        "CJ=F", "KT=F", "CL=F", "HG=F", "TT=F", "GC=F", "HE=F", "HO=F",
        "LE=F", "NG=F", "YO=F", "SI=F", "ZC=F", "ZS=F", "ZW=F",
    ]
    rebalance = "M"
    lookback = 2520
    expanding = True
    fields = ["open"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe]
        opens = ctx.bars["open"][self.universe]
        month = closes.index.to_period("M")
        first_session = ~month.duplicated()

        month_close = closes.groupby(month).last()
        first_open = opens.loc[first_session]
        previous_close = closes.ffill().shift(1).loc[first_session]
        month_open = first_open.where(first_open > 0).fillna(previous_close)
        month_open.index = month[first_session]

        ratio = month_close / month_open
        log_returns = np.log(ratio.where(ratio > 0)).mask(month_close.isna(), 0.0)
        if not ctx.is_month_end:
            log_returns = log_returns.iloc[:-1]
        if len(log_returns) < WINDOW_MONTHS:
            return {}
        window = log_returns.iloc[-WINDOW_MONTHS:]

        # Every market needs a full window before any position is taken.
        for ticker in self.universe:
            first_date = closes[ticker].first_valid_index()
            if first_date is None:
                return {}
            start = first_date.to_period("M")
            if first_date.day > FIRST_SESSION_MAX_DAY or not np.isfinite(month_open.at[start, ticker]):
                start = start + 1
            if start > window.index[0]:
                return {}

        weakest: str | None = None
        lowest = float("inf")
        for ticker in self.universe:
            forecast = ssa_forecast(window[ticker].to_numpy(dtype=float))
            if np.isfinite(forecast) and forecast < lowest:
                weakest, lowest = ticker, forecast

        if weakest is None:
            return {}
        return {weakest: SHORT_WEIGHT}
