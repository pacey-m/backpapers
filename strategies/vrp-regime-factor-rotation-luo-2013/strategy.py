"""Equity style rotation on the variance risk premium and a risk regime.

Paper: Luo, Y., Wang, S. and Jussa, J., "Dynamic allocation: extremes, tail
dependence, and regime Shifts" (Deutsche Bank research, September 2013; posted
to arXiv in 2025). arXiv:2506.12587, doi:10.48550/arxiv.2506.12587

Rules (meta.json "rules"):
1. Decide on the last session of each month. Use only data up to and including
   that day. The month-end value of a series is its value on the last session of
   the calendar month.
2. Five style spreads, in this order: value (VLUE), momentum (MTUM), quality
   (QUAL), size (IWM), low volatility (USMV). The monthly return of a spread is
   the ETF's month-end to month-end simple return minus SPY's return over the
   same month.
3. Variance risk premium at month-end m: VRP = (^VIX close)^2 minus the realised
   variance of SPY, where realised variance = 10000 * (252/21) * sum of the
   squared daily simple returns of SPY over the 21 sessions ending at m.
4. Reference portfolio daily return: 0.5 * SPY + 0.4 * AGG + 0.1 * DBC daily
   simple returns.
5. Risk estimate: an exponentially weighted variance of the reference return,
   v_t = 0.94 * v_(t-1) + 0.06 * r_t^2, over all returns in the available price
   window. Start it at the mean of the first 60 squared returns, run the
   recursion from the first return, and discard the first 60 values. Let
   x_t = ln(sqrt(v_t)).
6. Regime threshold, re-estimated at every decision: split all retained daily
   x_t values into two clusters with one-dimensional 2-means. Start the centres
   at the 25th and 75th percentiles and iterate until assignments stop changing
   (at most 100 iterations). The threshold is the midpoint of the two centres.
7. Regime dummy at month-end m: D_m = 1 (high risk) if x on that day is above
   the current threshold, else 0.
8. Regression sample: the most recent month-ends that have VRP, D and both
   month-end prices, at most 31 month-ends, giving at most 30 pairs. Each pair
   links VRP and D at month-end m-1 to the spread return over month m.
9. For each spread separately, fit by ordinary least squares:
   return_m = b0 + b1 * VRP_(m-1) + b2 * D_(m-1). If D takes only one value in
   the sample, drop the D term.
10. Forecast each spread for next month with the fitted coefficients and the VRP
    and D of the current month-end.
11. Rank the five forecasts, breaking ties by the order above. Give +0.25 of NAV
    to each of the two ETFs with the highest forecasts and -0.25 to each of the
    two with the lowest. The middle one gets 0. The SPY legs cancel, so SPY,
    AGG, DBC and ^VIX have zero weight. Gross exposure is 100%, net is zero.
12. If fewer than 24 regression pairs are available, hold no positions.

Implementation notes
* lookback = 754 sessions (about three years), the most that the warm-up data
  can fill at the first decision. This holds 31 month-ends after the 60-return
  burn-in. The "available price window" of rules 5 and 6 is this window.
* The decision date (the last row) is treated as the current month-end. This
  also applies to the engine's one forced first decision, which is not a
  month-end.
* ^VIX is forward-filled onto the sessions if a value is missing.
* A month-end is usable only if x is defined there, 21 SPY returns precede it,
  and SPY and all five ETFs have prices (otherwise it is left out for all
  spreads). A pair needs two usable month-ends in consecutive calendar months.
* If the current month-end is not usable, hold no positions.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STYLES = ["VLUE", "MTUM", "QUAL", "IWM", "USMV"]
MARKET = "SPY"
VIX = "^VIX"
REFERENCE = {"SPY": 0.5, "AGG": 0.4, "DBC": 0.1}
RV_SESSIONS = 21
DECAY = 0.94
BURN_IN = 60
MAX_ITERATIONS = 100
MAX_MONTH_ENDS = 31
MIN_PAIRS = 24
LEG_WEIGHT = 0.25
LEGS = 2


def _log_volatility(returns: pd.Series) -> np.ndarray:
    """x_t = ln(sqrt(v_t)) by row; NaN during the burn-in and where undefined."""
    x = np.full(len(returns), np.nan)
    values = returns.to_numpy(dtype=float)
    rows = np.flatnonzero(np.isfinite(values))
    if len(rows) <= BURN_IN:
        return x
    squared = values[rows] ** 2
    variance = float(squared[:BURN_IN].mean())
    for count, (row, square) in enumerate(zip(rows, squared)):
        variance = DECAY * variance + (1.0 - DECAY) * float(square)
        if count >= BURN_IN and variance > 0.0:
            x[row] = 0.5 * math.log(variance)
    return x


def _regime_threshold(values: np.ndarray) -> float:
    """Midpoint of the two centres of a one-dimensional 2-means split."""
    low = float(np.percentile(values, 25))
    high = float(np.percentile(values, 75))
    previous = None
    for _ in range(MAX_ITERATIONS):
        upper = np.abs(values - high) < np.abs(values - low)
        if previous is not None and np.array_equal(upper, previous):
            break
        if (~upper).any():
            low = float(values[~upper].mean())
        if upper.any():
            high = float(values[upper].mean())
        previous = upper
    return 0.5 * (low + high)


class Strategy(BaseStrategy):
    universe = ["VLUE", "MTUM", "QUAL", "IWM", "USMV", "SPY", "AGG", "DBC", "^VIX"]
    rebalance = "M"
    lookback = 754

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        daily = prices / prices.shift(1) - 1.0

        reference = sum(share * daily[t] for t, share in REFERENCE.items())
        x = _log_volatility(reference)
        retained = x[np.isfinite(x)]
        if len(retained) == 0:
            return flat
        threshold = _regime_threshold(retained)

        spy_squared = daily[MARKET] ** 2
        realised_var = spy_squared.rolling(RV_SESSIONS).sum() * 10000.0 * 252.0 / RV_SESSIONS
        vrp = (prices[VIX].ffill() ** 2 - realised_var).to_numpy(dtype=float)
        closes = prices[STYLES + [MARKET]].to_numpy(dtype=float)

        rows = pd.Series(np.arange(len(prices)), index=prices.index)
        month_ends = rows.groupby(prices.index.to_period("M")).last().to_numpy()
        usable = [
            int(i)
            for i in month_ends
            if np.isfinite(x[i]) and np.isfinite(vrp[i]) and np.isfinite(closes[i]).all()
        ]
        current = len(prices) - 1
        if not usable or usable[-1] != current:
            return flat
        sample = usable[-MAX_MONTH_ENDS:]

        months = prices.index.year * 12 + prices.index.month
        pairs = [
            (start, end)
            for start, end in zip(sample[:-1], sample[1:])
            if months[end] - months[start] == 1
        ]
        if len(pairs) < MIN_PAIRS:
            return flat

        starts = np.array([start for start, _ in pairs])
        ends = np.array([end for _, end in pairs])
        monthly = closes[ends] / closes[starts] - 1.0
        spreads = monthly[:, :-1] - monthly[:, -1:]

        dummy = (x[starts] > threshold).astype(float)
        columns = [np.ones(len(pairs)), vrp[starts]]
        now = [1.0, float(vrp[current])]
        if dummy.min() != dummy.max():
            columns.append(dummy)
            now.append(1.0 if x[current] > threshold else 0.0)

        design = np.column_stack(columns)
        coefficients = np.linalg.lstsq(design, spreads, rcond=None)[0]
        forecasts = np.array(now) @ coefficients

        ranked = sorted(range(len(STYLES)), key=lambda k: (-float(forecasts[k]), k))
        target = dict(flat)
        for k in ranked[:LEGS]:
            target[STYLES[k]] = LEG_WEIGHT
        for k in ranked[-LEGS:]:
            target[STYLES[k]] = -LEG_WEIGHT
        return target
