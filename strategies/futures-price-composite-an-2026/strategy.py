"""Momentum, reversal and low-volatility composite on futures (long-short).

Paper: 安向京, Jiao, Z. and Chen, A. (2026), "StockASkill: A Local-First
AgentSkill for Intelligent Stock Selection", arXiv:2611.09528.
doi:10.48550/arxiv.2611.09528
(The paper scores stocks and ETFs; applying its price-based factors to futures
is this library's own test.)

Rules (meta.json "rules"):
1. Decide at the last session of each month, using daily closes of the 35
   futures up to and including that day.
2. A market is eligible if it has a close on the decision date and at least 251
   non-missing daily closes. All calculations for a market use its own
   non-missing closes, counted in its own observations back from the decision
   date (day t).
3. Momentum: close at t-21 divided by close at t-126, minus 1.
4. Reversal input: close at t divided by close at t-21, minus 1.
5. Volatility: sample standard deviation of the last 250 daily simple returns,
   multiplied by the square root of 250.
6. For each of the three measures, across eligible markets: take the median and
   the median absolute deviation from it (unscaled); clip values to the median
   plus or minus 3 times that deviation; then subtract the mean of the clipped
   values and divide by their sample standard deviation to get z.
7. Scores are the standard normal CDF of z for momentum, of -z for the reversal
   input and of -z for volatility. The composite score is the simple average of
   the three scores.
8. Rank eligible markets by composite score. With N eligible markets and
   k = floor(N/3), go long the k highest and short the k lowest.
9. Within the long leg, weights are proportional to 1/volatility and sum to
   +100% of NAV. Within the short leg, weights are proportional to 1/volatility
   and sum to -100% of NAV. Gross exposure is 200% and net notional exposure is
   zero.
10. All other markets get zero weight. Positions are held until the next
    month-end. If fewer than 6 markets are eligible, hold nothing.

Implementation notes
* lookback = 300 sessions, which leaves room for missing days while still giving
  251 non-missing closes. "At least 251 closes" is counted within this window.
* Markets with zero or non-finite volatility (or a non-finite momentum or
  reversal value) are treated as ineligible.
* If a measure's median absolute deviation is zero, its values are not clipped.
  If the clipped values have zero standard deviation, z = 0 for every market.
* Ties in the composite score keep the order of the instruments list (stable
  sort), so among tied markets the earlier one ranks higher.
* The engine's one forced initial decision is not a month-end; the latest close
  is day t there as well.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_CLOSES = 251
MOMENTUM_START = 126
SKIP = 21
VOL_RETURNS = 250
ANNUALISATION = 250
MAD_CLIP = 3.0
MIN_ELIGIBLE = 6
LEG_GROSS = 1.0


def _zscores(values: pd.Series) -> pd.Series:
    """Cross-sectional z-scores after clipping at the median +/- 3 MAD."""
    median = float(values.median())
    mad = float((values - median).abs().median())
    if mad > 0.0:
        values = values.clip(lower=median - MAD_CLIP * mad, upper=median + MAD_CLIP * mad)
    std = float(values.std(ddof=1))
    if not math.isfinite(std) or std <= 0.0:
        return pd.Series(0.0, index=values.index)
    return (values - float(values.mean())) / std


def _normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        momentum: dict[str, float] = {}
        reversal: dict[str, float] = {}
        volatility: dict[str, float] = {}

        # Iterating in universe order fixes the tie-break order.
        for ticker in self.universe:
            column = prices[ticker]
            if pd.isna(column.iloc[-1]):
                continue
            closes = column.dropna()
            if len(closes) < MIN_CLOSES:
                continue
            returns = closes.iloc[-(VOL_RETURNS + 1):].pct_change().iloc[1:]
            vol = float(returns.std(ddof=1)) * math.sqrt(ANNUALISATION)
            mom = float(closes.iloc[-(SKIP + 1)] / closes.iloc[-(MOMENTUM_START + 1)] - 1.0)
            rev = float(closes.iloc[-1] / closes.iloc[-(SKIP + 1)] - 1.0)
            if not (np.isfinite(vol) and vol > 0.0 and np.isfinite(mom) and np.isfinite(rev)):
                continue
            momentum[ticker] = mom
            reversal[ticker] = rev
            volatility[ticker] = vol

        target = {ticker: 0.0 for ticker in self.universe}
        eligible = list(volatility)
        if len(eligible) < MIN_ELIGIBLE:
            return target

        z_mom = _zscores(pd.Series(momentum))
        z_rev = _zscores(pd.Series(reversal))
        z_vol = _zscores(pd.Series(volatility))
        composite = {
            t: (
                _normal_cdf(float(z_mom[t]))
                + _normal_cdf(-float(z_rev[t]))
                + _normal_cdf(-float(z_vol[t]))
            ) / 3.0
            for t in eligible
        }

        ranked = sorted(eligible, key=lambda t: -composite[t])
        k = len(ranked) // 3
        for leg, sign in ((ranked[:k], 1.0), (ranked[-k:], -1.0)):
            total = sum(1.0 / volatility[t] for t in leg)
            for t in leg:
                target[t] = sign * LEG_GROSS * (1.0 / volatility[t]) / total
        return target
