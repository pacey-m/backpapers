"""State-dependent macro factor tilts across four asset classes.

Paper: Di Bonaventura, L. and Morini, R. (2024), "How Do Macro-Financial Factors
Influence Asset Classes' Performance? An Empirical Analysis", Research Square.
doi:10.21203/rs.3.rs-5431562/v1

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. Take month-end values (last
   available close of each calendar month) of ^VIX, ^MOVE, USO, ^IRX and UUP
   from all the history visible on the decision date (up to about 700 sessions,
   roughly 33 month-ends). If fewer than 18 month-ends with data for all five
   series are available, hold nothing.
2. Build four factor series on those month-ends. Volatility: the simple average
   of the z-scores of ^VIX and ^MOVE, each standardised with its mean and
   standard deviation over the available month-ends. Inflation: the USO month-end
   price. Monetary policy: the ^IRX month-end yield level. Dollar: the UUP
   month-end price.
3. Initial condition of each factor: compare the latest value with the 25th and
   75th percentiles of that factor's available month-end values (including the
   latest). Low if below the 25th percentile, high if above the 75th percentile,
   otherwise medium.
4. Direction of each factor: d = latest value minus the value nine month-ends
   earlier. The threshold is the 25th percentile of the absolute nine-month
   differences over all available month-ends. The factor is rising if
   d > threshold, falling if d < -threshold, and stable otherwise. The past
   direction is used as the forecast for the next nine months.
5. For each factor, read a sign (+1 long, -1 short) for each asset from the table
   below, in the order SPY, IEF, HYG, GSG. A stable factor gives 0 for all four
   assets.
6. Volatility. Low and rising: -1, +1, -1, +1. Low and falling: +1, +1, +1, +1.
   Medium and rising: -1, +1, -1, -1. Medium and falling: +1, -1, +1, +1.
   High and rising: -1, +1, -1, -1. High and falling: +1, -1, +1, +1.
7. Inflation. Low and rising: +1, -1, +1, +1. Low and falling: +1, +1, +1, -1.
   Medium and rising: +1, -1, -1, +1. Medium and falling: +1, +1, +1, -1.
   High and rising: -1, -1, -1, +1. High and falling: -1, +1, -1, -1.
8. Monetary policy. Low and rising: -1, -1, -1, +1. Low and falling:
   +1, +1, +1, +1. Medium and rising: -1, -1, -1, -1. Medium and falling:
   +1, +1, +1, +1. High and rising: -1, -1, -1, -1. High and falling:
   +1, +1, +1, -1.
9. Dollar. Low and rising: -1, +1, -1, -1. Low and falling: -1, +1, -1, +1.
   Medium and rising: -1, -1, -1, -1. Medium and falling: +1, +1, +1, +1.
   High and rising: -1, -1, -1, -1. High and falling: +1, +1, -1, -1.
10. Each asset's score is the sum of its four factor signs divided by 4. Its
    target weight is 0.5 times the score, so each weight lies between -0.5 and
    +0.5 and gross exposure is at most 2. The signal-only tickers always have
    weight 0. Unused capital stays in cash.

Implementation notes
* lookback = 700 sessions. Signal series are forward-filled within the window
  (^MOVE and ^IRX can have gaps), then the last value of each calendar month is
  taken. Month-ends where any of the five signals is still missing are dropped.
* The decision date's close counts as the latest month-end (this also applies to
  the engine's one forced initial decision, which is not a month-end).
* "Nine month-ends earlier" is index -10 of the monthly series.
* Standard deviations are sample (ddof=1). Percentiles use linear
  interpolation. A constant volatility series (zero deviation) gets z-scores of 0.
* A traded ETF with no price on the decision date gets weight 0.
* ^IRX is a yield level, so only differences are used, never ratios.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["SPY", "IEF", "HYG", "GSG"]
SIGNALS = ["^VIX", "^MOVE", "USO", "^IRX", "UUP"]
MIN_MONTHS = 18
DIRECTION_MONTHS = 9
LOW_PCT = 25.0
HIGH_PCT = 75.0
THRESHOLD_PCT = 25.0
MAX_ASSET_WEIGHT = 0.5

# (initial condition, direction) -> signs in the order of TRADED.
VOLATILITY_SIGNS = {
    ("low", "rising"): (-1, 1, -1, 1),
    ("low", "falling"): (1, 1, 1, 1),
    ("medium", "rising"): (-1, 1, -1, -1),
    ("medium", "falling"): (1, -1, 1, 1),
    ("high", "rising"): (-1, 1, -1, -1),
    ("high", "falling"): (1, -1, 1, 1),
}
INFLATION_SIGNS = {
    ("low", "rising"): (1, -1, 1, 1),
    ("low", "falling"): (1, 1, 1, -1),
    ("medium", "rising"): (1, -1, -1, 1),
    ("medium", "falling"): (1, 1, 1, -1),
    ("high", "rising"): (-1, -1, -1, 1),
    ("high", "falling"): (-1, 1, -1, -1),
}
MONETARY_SIGNS = {
    ("low", "rising"): (-1, -1, -1, 1),
    ("low", "falling"): (1, 1, 1, 1),
    ("medium", "rising"): (-1, -1, -1, -1),
    ("medium", "falling"): (1, 1, 1, 1),
    ("high", "rising"): (-1, -1, -1, -1),
    ("high", "falling"): (1, 1, 1, -1),
}
DOLLAR_SIGNS = {
    ("low", "rising"): (-1, 1, -1, -1),
    ("low", "falling"): (-1, 1, -1, 1),
    ("medium", "rising"): (-1, -1, -1, -1),
    ("medium", "falling"): (1, 1, 1, 1),
    ("high", "rising"): (-1, -1, -1, -1),
    ("high", "falling"): (1, 1, -1, -1),
}


def _zscore(series: pd.Series) -> pd.Series:
    std = float(series.std(ddof=1))
    if std <= 0.0:
        return series * 0.0
    return (series - series.mean()) / std


def _state(factor: pd.Series) -> tuple[str, str]:
    """(initial condition, direction) of a monthly factor series."""
    values = factor.to_numpy(dtype=float)
    latest = values[-1]

    low, high = np.percentile(values, [LOW_PCT, HIGH_PCT])
    if latest < low:
        level = "low"
    elif latest > high:
        level = "high"
    else:
        level = "medium"

    changes = values[DIRECTION_MONTHS:] - values[:-DIRECTION_MONTHS]
    threshold = np.percentile(np.abs(changes), THRESHOLD_PCT)
    change = changes[-1]
    if change > threshold:
        direction = "rising"
    elif change < -threshold:
        direction = "falling"
    else:
        direction = "stable"
    return level, direction


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "HYG", "GSG", "^VIX", "^MOVE", "USO", "^IRX", "UUP"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        filled = prices[SIGNALS].ffill()
        monthly = filled.groupby(filled.index.to_period("M")).last().dropna()
        if len(monthly) < MIN_MONTHS:
            return target

        volatility = (_zscore(monthly["^VIX"]) + _zscore(monthly["^MOVE"])) / 2.0
        factors = [
            (volatility, VOLATILITY_SIGNS),
            (monthly["USO"], INFLATION_SIGNS),
            (monthly["^IRX"], MONETARY_SIGNS),
            (monthly["UUP"], DOLLAR_SIGNS),
        ]

        totals = [0, 0, 0, 0]
        for factor, table in factors:
            # A stable factor is not in the table and contributes 0.
            signs = table.get(_state(factor), (0, 0, 0, 0))
            totals = [total + sign for total, sign in zip(totals, signs)]

        latest = prices.iloc[-1]
        for ticker, total in zip(TRADED, totals):
            if pd.notna(latest[ticker]):
                target[ticker] = float(MAX_ASSET_WEIGHT * total / len(factors))
        return target
