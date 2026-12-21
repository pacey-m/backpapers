"""Percentile-score tactical allocation (trend, risk, valuation proxy).

Paper: Schnetzer, M. (2020), "How Good Is Tactical Asset Allocation Using
Standard Indicators?", The Journal of Portfolio Management.
doi:10.3905/jpm.2020.1.145

Rules (meta.json "rules"):
1. Universe: equities SPY, EWU, EZU, EWJ; bonds IEF, BWX. Decide on the last
   session of each month using daily adjusted closes (up to about 700 sessions
   of history).
2. For each asset and each day t in the available history, compute three
   indicators. Trend: close / 200-day simple moving average - 1 (higher is more
   attractive). Risk: minus the 63-day standard deviation of daily returns
   (calmer is more attractive). Valuation proxy: minus (close / 500-day mean of
   closes - 1), i.e. cheaper relative to its long-run average is more
   attractive; compute it only when 500 days of history exist, otherwise use
   the 250-day mean.
3. For each indicator, take the percentile rank (0 to 1) of its latest value
   within that asset's own series of that indicator over the available history
   (all days where it is defined).
4. Asset score = equal-weighted mean of the three percentiles, minus 0.5.
5. Within each group (equities, bonds) subtract the group's mean score from
   each asset's score to get a relative tilt. Group weights = tilt / sum of
   absolute tilts in the group, times 0.5. Each group is then dollar-neutral
   with 0.5 gross, so total gross is 1.0 (long the best-scored assets, short
   the worst-scored).
6. If all tilts in a group are zero, hold no position in that group. Weights
   stay fixed until the next month-end. Cash earns nothing.

Implementation notes
* Indicators are rolling series over the window passed in (lookback = 700).
* Valuation proxy, read per day: on each day the 500-day mean is used where it
  is defined (500 closes available up to that day), otherwise the 250-day mean.
* Percentile rank = fraction of the indicator's defined values (including the
  latest) that are <= the latest value.
* An indicator whose latest value is undefined is skipped; the asset score is
  the mean of the available percentiles. An asset with none is unscored. If
  fewer than 2 assets in a group are scored, that group holds no position.
* Standard deviation uses pandas' default sample estimator (ddof=1).
* The engine's forced first decision is not a month-end; the rules are applied
  to the latest close there as well.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITIES = ["SPY", "EWU", "EZU", "EWJ"]
BONDS = ["IEF", "BWX"]
TREND_WINDOW = 200
RISK_WINDOW = 63
VALUE_LONG = 500
VALUE_SHORT = 250
GROUP_GROSS = 0.5
EPS = 1e-12


def _percentile(series: pd.Series) -> float | None:
    s = series.dropna()
    if s.empty or pd.isna(series.iloc[-1]):
        return None
    latest = float(series.iloc[-1])
    return float((s <= latest).mean())


def _score(close: pd.Series) -> float | None:
    close = close.dropna()
    if len(close) < 2:
        return None
    trend = close / close.rolling(TREND_WINDOW).mean() - 1.0
    rets = close / close.shift(1) - 1.0
    risk = -rets.rolling(RISK_WINDOW).std()
    mean_long = close.rolling(VALUE_LONG).mean()
    mean_short = close.rolling(VALUE_SHORT).mean()
    long_mean = mean_long.where(mean_long.notna(), mean_short)
    value = -(close / long_mean - 1.0)
    pcts = [p for p in (_percentile(trend), _percentile(risk), _percentile(value)) if p is not None]
    if not pcts:
        return None
    return sum(pcts) / len(pcts) - 0.5


def _group_weights(scores: dict[str, float]) -> dict[str, float]:
    if len(scores) < 2:
        return {}
    mean = sum(scores.values()) / len(scores)
    tilts = {t: s - mean for t, s in scores.items()}
    gross = sum(abs(v) for v in tilts.values())
    if gross <= EPS or not math.isfinite(gross):
        return {}
    return {t: float(v / gross * GROUP_GROSS) for t, v in tilts.items()}


class Strategy(BaseStrategy):
    universe = ["SPY", "EWU", "EZU", "EWJ", "IEF", "BWX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        for group in (EQUITIES, BONDS):
            scores: dict[str, float] = {}
            for t in group:
                s = _score(prices[t])
                if s is not None and math.isfinite(s):
                    scores[t] = s
            out.update(_group_weights(scores))
        return out
