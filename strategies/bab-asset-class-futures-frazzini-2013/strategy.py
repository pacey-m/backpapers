"""Betting against beta in currency and commodity futures.

Paper: Frazzini, A. and Pedersen, L. H. (2014), "Betting against beta",
Journal of Financial Economics. doi:10.1016/j.jfineco.2013.10.005

Rules (meta.json "rules"):
1. There are two separate groups, each with its own betting-against-beta
   portfolio: currencies (6E, 6J, 6B, 6A, 6C, 6S, 6N) and commodities (CL, BZ,
   NG, RB, HO, GC, SI, HG, PL, ZC, ZS, ZW, ZM, ZL, LE, HE, GF, KT, YO, CJ, TT).
   No market is ranked against a market of the other group.
2. Rebalance on the last session of each month. Use daily simple returns of the
   futures, which are already excess returns, and treat a long weight as positive
   notional exposure.
3. Each group has its own benchmark. The currency benchmark is a GDP-weighted
   average of the seven currency futures' daily returns, using fixed approximate
   2017 GDP weights: 6E 12.6, 6J 4.9, 6B 2.7, 6C 1.65, 6A 1.38, 6S 0.70,
   6N 0.21, normalised to sum to 1. The commodity benchmark gives every
   commodity equal risk: weights proportional to 1 divided by the standard
   deviation of its daily returns over the last 252 sessions, normalised to sum
   to 1. In both, weights are renormalised over the markets with data.
4. For each market, regress its daily return over the last 252 sessions on an
   intercept, the same-day benchmark return and the benchmark returns of each of
   the 5 previous sessions. Require at least 200 observations. The raw beta is
   the sum of the six slopes.
5. Shrink each raw beta halfway towards one: beta = 0.5 x raw beta + 0.5.
6. Within each group, rank the markets by beta in ascending order (rank 1 =
   lowest) and subtract the average rank from each rank. Markets below the
   average rank form the low-beta portfolio and markets above it the high-beta
   portfolio. Each market's weight in its portfolio is proportional to the
   absolute distance of its rank from the average, and each portfolio's weights
   sum to 1.
7. Compute each portfolio's beta as the weighted sum of its markets' shrunk
   betas. The group's position is long the low-beta portfolio times 1 divided by
   its beta, and short the high-beta portfolio times 1 divided by its beta, so
   that the expected beta is zero.
8. Scale each group's portfolio to 10% annualised volatility: leverage = 0.10
   divided by the volatility of that group's own past monthly strategy returns
   (rules 2 to 7 applied at earlier month-ends, each held for the following
   month, before costs), using up to the last 36 completed months. Use however
   many months the price window allows, and at least 12.
9. Combine the two scaled group portfolios with equal weight, 50% each. A group
   that cannot yet be computed gets no weight and the other keeps its 50%.
10. If the sum of absolute weights across all futures exceeds 2, scale all
    weights down proportionally to a sum of 2 (engine limit).

Implementation notes
* Daily returns are not forward-filled: a return next to a missing price is
  missing.
* At each formation date the commodity benchmark's inverse-volatility weights are
  computed once, from the 252 sessions ending that date, and applied to every day
  of that date's regression (including the lagged days).
* A market is eligible at a formation date if it has a price that day and at
  least 200 complete regression rows within the last 252 sessions.
* Tied betas get average ranks. A group needs at least 4 eligible markets. If
  either portfolio's beta is 0.1 or less, the group is not computable for that
  formation date.
* A past month's factor return is the sum of formation weight x (close at the
  next month-end / close at formation - 1). Volatility is the sample standard
  deviation of these returns x sqrt(12). Months whose formation was not
  computable are left out.
* On the engine's forced initial decision (not a month-end), the positions are
  formed at that date and the unfinished month is not used for volatility.
* lookback = 700 sessions gives roughly 20 past factor months.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# Approximate 2017 GDP, used only as relative weights.
GDP_WEIGHTS = {
    "6E=F": 12.6,
    "6J=F": 4.9,
    "6B=F": 2.7,
    "6C=F": 1.65,
    "6A=F": 1.38,
    "6S=F": 0.70,
    "6N=F": 0.21,
}
CURRENCIES = ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6N=F"]
COMMODITIES = [
    "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
    "GC=F", "SI=F", "HG=F", "PL=F",
    "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
    "LE=F", "HE=F", "GF=F",
    "KT=F", "YO=F", "CJ=F", "TT=F",
]

BENCH_VOL_WINDOW = 252
BETA_WINDOW = 252
LAGS = 5
MIN_OBS = 200
SHRINK = 0.5
MIN_MARKETS = 4
MIN_PORTFOLIO_BETA = 0.1
TARGET_VOL = 0.10
MAX_VOL_MONTHS = 36
MIN_VOL_MONTHS = 12
GROUP_SHARE = 0.5
MAX_GROSS = 2.0


def _benchmark_weights(window: pd.DataFrame, gdp_weighted: bool) -> np.ndarray:
    """Benchmark weights before the day-by-day renormalisation."""
    if gdp_weighted:
        raw = pd.Series(GDP_WEIGHTS).reindex(window.columns)
    else:
        std = window.iloc[-BENCH_VOL_WINDOW:].std()
        raw = 1.0 / std.where(std > 0.0)
    raw = raw.fillna(0.0)
    total = float(raw.sum())
    if total <= 0.0:
        return np.zeros(len(raw))
    return (raw / total).to_numpy(dtype=float)


def _position(
    returns: pd.DataFrame, closes: pd.DataFrame, row: int, gdp_weighted: bool
) -> pd.Series | None:
    """Rules 3 to 7 for one group, using data up to and including ``row``."""
    window = returns.iloc[max(0, row + 1 - BETA_WINDOW - LAGS) : row + 1]
    if len(window) < MIN_OBS:
        return None

    values = window.to_numpy(dtype=float)
    present = np.isfinite(values)
    base = _benchmark_weights(window, gdp_weighted)
    total = present.astype(float) @ base
    bench = np.full(len(window), np.nan)
    np.divide(np.where(present, values, 0.0) @ base, total, out=bench, where=total > 0.0)

    # Columns: intercept, benchmark lag 0, ..., benchmark lag LAGS.
    design = np.full((len(window), LAGS + 2), np.nan)
    design[:, 0] = 1.0
    for lag in range(LAGS + 1):
        design[lag:, lag + 1] = bench[: len(bench) - lag]
    design = design[-BETA_WINDOW:]
    target = values[-BETA_WINDOW:]
    complete = np.isfinite(design).all(axis=1)

    price_now = closes.iloc[row]
    betas: dict[str, float] = {}
    for j, ticker in enumerate(returns.columns):
        if not np.isfinite(price_now[ticker]):
            continue
        use = complete & np.isfinite(target[:, j])
        if int(use.sum()) < MIN_OBS:
            continue
        coef = np.linalg.lstsq(design[use], target[use, j], rcond=None)[0]
        raw_beta = float(coef[1:].sum())
        betas[ticker] = SHRINK * raw_beta + (1.0 - SHRINK)

    if len(betas) < MIN_MARKETS:
        return None
    beta = pd.Series(betas)
    rank = beta.rank(method="average")
    distance = rank - rank.mean()
    low = (-distance).clip(lower=0.0)
    high = distance.clip(lower=0.0)
    if float(low.sum()) <= 0.0 or float(high.sum()) <= 0.0:
        return None
    low = low / low.sum()
    high = high / high.sum()
    beta_low = float((low * beta).sum())
    beta_high = float((high * beta).sum())
    if beta_low <= MIN_PORTFOLIO_BETA or beta_high <= MIN_PORTFOLIO_BETA:
        return None
    return low / beta_low - high / beta_high


def _scaled_position(
    closes: pd.DataFrame, month_ends: list[int], gdp_weighted: bool
) -> pd.Series | None:
    """One group's position at the last row, scaled to the target volatility.

    ``month_ends`` are the row numbers of the completed month-ends.
    """
    returns = closes.pct_change().replace([np.inf, -np.inf], np.nan)
    current = _position(returns, closes, len(closes) - 1, gdp_weighted)
    if current is None:
        return None

    periods = list(zip(month_ends[:-1], month_ends[1:]))[-MAX_VOL_MONTHS:]
    monthly: list[float] = []
    for start, end in periods:
        held = _position(returns, closes, start, gdp_weighted)
        if held is None:
            continue
        change = closes.iloc[end][held.index] / closes.iloc[start][held.index] - 1.0
        monthly.append(float((held * change).sum()))

    if len(monthly) < MIN_VOL_MONTHS:
        return None
    vol = float(np.std(monthly, ddof=1)) * math.sqrt(12.0)
    if not math.isfinite(vol) or vol <= 0.0:
        return None
    return current * (TARGET_VOL / vol)


class Strategy(BaseStrategy):
    universe = CURRENCIES + COMMODITIES
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_key = np.asarray(prices.index.year) * 12 + np.asarray(prices.index.month)
        last_of_month = np.append(month_key[1:] != month_key[:-1], True)
        month_ends = [int(i) for i in np.flatnonzero(last_of_month)]
        if not ctx.is_month_end:
            month_ends = month_ends[:-1]

        target = {ticker: 0.0 for ticker in self.universe}
        for group, gdp_weighted in ((CURRENCIES, True), (COMMODITIES, False)):
            position = _scaled_position(prices[group], month_ends, gdp_weighted)
            if position is None:
                continue
            for ticker, value in position.items():
                if math.isfinite(value):
                    target[ticker] = GROUP_SHARE * float(value)

        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            target = {ticker: w * scale for ticker, w in target.items()}
        return target
