"""Multi-characteristic return forecast across futures markets.

Paper: Haugen, R. A. and Baker, N. L. (1996), "Commonality in the determinants
of expected stock returns", Journal of Financial Economics 41(3), 401-439.
doi:10.1016/0304-405x(95)00868-f

Rules (meta.json "rules"):
1. Universe: the 20 front-month futures ES, NQ, YM, ZN, ZB, CL, NG, GC, SI, HG,
   ZC, ZS, ZW, LE, HE, 6E, 6J, 6B, 6A and 6C. Decide on the last session of each
   month.
2. Month-end prices are the back-adjusted close on the last session of each
   calendar month in the available history (forward-fill a missing close). The
   decision date is the current month-end t.
3. For each market at each month-end s, compute five characteristics: the returns
   P(s)/P(s-k) - 1 over the past k = 1, 3, 6 and 12 month-ends, and the
   volatility, defined as the sample standard deviation of daily simple returns
   on the sessions after month-end s-12 up to and including month-end s.
4. At each month-end s, standardise each characteristic across the markets that
   have all five (subtract the cross-sectional mean, divide by the
   cross-sectional sample standard deviation), then clip the scores to the range
   -3 to +3. A characteristic with zero dispersion is set to 0 for all markets.
5. For each of the 12 month-ends s = t-12, ..., t-1, run one ordinary least
   squares regression across markets of the raw return from month-end s to s+1
   on an intercept and the five standardised characteristics measured at s. Use
   only markets with complete data, and require at least 10 of them for the
   regression to count.
6. Average each of the five slope coefficients with equal weight over these 12
   regressions. All 12 must be available (25 month-ends of history), otherwise
   hold no positions.
7. The forecast for each market at t is the sum of the five average slopes times
   its standardised characteristics at t (the intercept is left out because it
   does not change the ranking).
8. Rank the markets by forecast. With N markets having a forecast, let
   K = floor(N/4) (5 when all 20 are available). Go long the K highest and short
   the K lowest, breaking ties by the order of the universe list.
9. Each long position has weight +1/K and each short position -1/K (100% long and
   100% short notional, gross exposure 200%). All other markets have weight 0.
   Weights are reset at every month-end.

Implementation notes
* Month-end prices are the last row of each calendar month of the forward-filled
  window. The decision date's close is the latest one. (The engine's one forced
  initial decision is not a month-end; there the latest close stands in for it.)
* lookback = 530 sessions always contains the 25 month-ends t-24, ..., t and all
  daily returns after month-end t-24.
* Ties: there is one ranking, highest forecast first, with equal forecasts kept
  in universe order. Longs are its first K markets and shorts its last K, so no
  market can be on both sides.
* As in the extraction notes, no positions are held if N is below 10 at t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = [
    "ES=F", "NQ=F", "YM=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "SI=F", "HG=F",
    "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
]
RETURN_HORIZONS = (1, 3, 6, 12)
VOL_MONTHS = 12
REGRESSIONS = 12
MIN_MARKETS = 10
CLIP = 3.0
FRACTION_DIVISOR = 4
ZERO_DISPERSION = 1e-12


def _scores(
    monthly: pd.DataFrame, daily: pd.DataFrame, months: pd.PeriodIndex, s: int
) -> pd.DataFrame:
    """Standardised, clipped characteristics at month-end number ``s``."""
    now = monthly.iloc[s]
    columns = {f"ret{k}": now / monthly.iloc[s - k] - 1.0 for k in RETURN_HORIZONS}
    in_window = (months > monthly.index[s - VOL_MONTHS]) & (months <= monthly.index[s])
    columns["vol"] = daily.loc[in_window].std(ddof=1)

    raw = pd.DataFrame(columns, index=monthly.columns)
    raw = raw.loc[np.isfinite(raw).all(axis=1)]

    mean = raw.mean()
    std = raw.std(ddof=1)
    usable = std > ZERO_DISPERSION
    scores = (raw - mean) / std.where(usable)
    scores = scores.clip(lower=-CLIP, upper=CLIP)
    return scores.fillna(0.0)


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "M"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        filled = prices[self.universe].ffill()
        months = filled.index.to_period("M")
        monthly = filled.groupby(months).last()
        last = len(monthly) - 1
        if last < REGRESSIONS + VOL_MONTHS:
            return flat
        daily = filled / filled.shift(1) - 1.0

        slopes = []
        for s in range(last - REGRESSIONS, last):
            scores = _scores(monthly, daily, months, s)
            next_return = (monthly.iloc[s + 1] / monthly.iloc[s] - 1.0).reindex(scores.index)
            next_return = next_return.loc[np.isfinite(next_return)]
            if len(next_return) < MIN_MARKETS:
                return flat
            x = scores.loc[next_return.index].to_numpy(dtype=float)
            design = np.column_stack([np.ones(len(x)), x])
            coef = np.linalg.lstsq(design, next_return.to_numpy(dtype=float), rcond=None)[0]
            slopes.append(coef[1:])
        average_slopes = np.mean(slopes, axis=0)

        current = _scores(monthly, daily, months, last)
        count = len(current)
        k = count // FRACTION_DIVISOR
        if count < MIN_MARKETS or k == 0:
            return flat
        forecast = current.to_numpy(dtype=float) @ average_slopes

        # ``current`` is in universe order, so a stable sort breaks ties by that order.
        order = np.argsort(-forecast, kind="stable")
        ranked = [current.index[i] for i in order]

        weights = dict(flat)
        for ticker in ranked[:k]:
            weights[ticker] = 1.0 / k
        for ticker in ranked[-k:]:
            weights[ticker] = -1.0 / k
        return weights
