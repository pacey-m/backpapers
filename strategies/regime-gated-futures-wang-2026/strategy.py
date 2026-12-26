"""Volatility-regime-gated momentum, reversal and carry in futures.

Paper: Wang, Y. and Fan, M. (2026), "Multi-Agent Quantitative Investment
Strategies", Preprints.org. doi:10.20944/preprints202611.3057.v1

Rules (meta.json "rules"):
1. Decide on the last session of each month T, using only data in the history
   window up to and including T. A month-end is the last session of a calendar
   month in the window (T included).
2. Signals for each market i at a month-end s, using positions counted in
   sessions: momentum = close[s-21] / close[s-252] - 1; reversal =
   -(close[s] / close[s-21] - 1); carry = the market's annualised roll yield on
   the decision date (used only at s = T).
3. Volatility of market i at s: standard deviation of its daily returns over the
   63 sessions ending at s, times sqrt(252).
4. Signal portfolio at s: among markets with a valid signal and positive
   volatility (at least 10, otherwise the portfolio is empty), rank the signal
   values ascending (average ranks for ties), subtract the mean rank, divide
   each by the market's volatility at s, then scale so that the sum of absolute
   weights equals 1. Higher signal means long, lower means short.
5. Regime variable V(s) for each month-end s with at least 63 daily returns
   behind it: the cross-market median of the 21-session annualised standard
   deviation of daily returns ending at s, each market's figure first divided by
   its own standard deviation of daily returns (annualised) over the whole
   history window up to T.
6. Regimes: take the 1/3 and 2/3 quantiles of all available V(s) in the window
   up to and including T. A month-end is low-volatility if V(s) is at or below
   the 1/3 quantile, high-volatility if above the 2/3 quantile, and medium
   otherwise. The same two thresholds label T and all past month-ends.
7. Past performance: for momentum and reversal separately, for every past
   month-end s < T that has 252 sessions of history behind it, form the signal
   portfolio at s and compute its return to the next month-end as the sum of
   weight times the market's simple price return over that interval.
8. Gate: keep only the past months whose formation date s is in the same regime
   as T. For momentum and for reversal compute the mean of those returns divided
   by their standard deviation, and set the score to that ratio if positive,
   otherwise 0.
9. Signal weights: carry always gets 1/3. Momentum and reversal share the
   remaining 2/3 in proportion to their scores. If fewer than 4 past months fall
   in the current regime, or both scores are 0, momentum and reversal get 1/3
   each.
10. Target weights: form the three signal portfolios at T, add them using the
    signal weights, then rescale the combined weights so that the sum of
    absolute values is 1.5. If a signal portfolio at T is empty, it contributes
    nothing before rescaling. If the combined weights are all zero, hold no
    positions.

Implementation notes
* Returns are price ratios only (the series are back-adjusted). Prices are never
  forward-filled: a market lacking the full history a signal or volatility needs
  is left out of that portfolio, and a missing holding-month return counts as 0.
* The decision date is the last row, so it is the "next month-end" of the last
  past formation date. (At the engine's forced initial decision, which is not a
  calendar month-end, the latest session stands in for T.)
* An empty past signal portfolio has a return of 0 (an empty sum).
* Standard deviations are sample ones (ddof=1). The sqrt(252) annualisation in
  V(s) cancels between numerator and denominator, so it is omitted there. If
  the returns in a regime have zero standard deviation, the score is 0.
* lookback = 700 sessions.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_LONG = 252
MOM_SKIP = 21
REV_WINDOW = 21
VOL_WINDOW = 63
REGIME_VOL_WINDOW = 21
REGIME_MIN_RETURNS = 63
MIN_MARKETS = 10
MIN_REGIME_MONTHS = 4
CARRY_WEIGHT = 1.0 / 3.0
TIMING_WEIGHT = 2.0 / 3.0
GROSS = 1.5
ANNUAL = 252


def signal_portfolio(signal: pd.Series, vol: pd.Series) -> pd.Series:
    """Inverse-volatility demeaned-rank weights with gross 1 (all zero if empty)."""
    weights = pd.Series(0.0, index=signal.index)
    valid = np.isfinite(signal) & np.isfinite(vol) & (vol > 0.0)
    if int(valid.sum()) < MIN_MARKETS:
        return weights
    ranks = signal[valid].rank(method="average")
    raw = (ranks - ranks.mean()) / vol[valid]
    gross = float(raw.abs().sum())
    if gross > 0.0:
        weights.loc[raw.index] = raw / gross
    return weights


def momentum(prices: pd.DataFrame, s: int) -> pd.Series:
    if s < MOM_LONG:
        return pd.Series(np.nan, index=prices.columns)
    return prices.iloc[s - MOM_SKIP] / prices.iloc[s - MOM_LONG] - 1.0


def reversal(prices: pd.DataFrame, s: int) -> pd.Series:
    if s < REV_WINDOW:
        return pd.Series(np.nan, index=prices.columns)
    return -(prices.iloc[s] / prices.iloc[s - REV_WINDOW] - 1.0)


def regime(value: float, low: float, high: float) -> int:
    """0 = low, 1 = medium, 2 = high volatility."""
    if value <= low:
        return 0
    if value > high:
        return 2
    return 1


def score(returns: list[float]) -> float:
    values = np.array(returns, dtype=float)
    std = float(values.std(ddof=1))
    if not std > 0.0:
        return 0.0
    return max(float(values.mean()) / std, 0.0)


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.reindex(columns=self.universe)
        n = len(close)
        t = n - 1
        months = close.index.to_period("M")
        month_ends = np.append(np.flatnonzero(months[:-1] != months[1:]), t)

        daily = close / close.shift(1) - 1.0
        vol = daily.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).std() * math.sqrt(ANNUAL)

        mom_weight, rev_weight = self._timing_weights(close, daily, vol, month_ends)

        carry = pd.Series(
            [ctx.carry.get(ticker, np.nan) for ticker in self.universe],
            index=self.universe,
            dtype=float,
        )
        vol_t = vol.iloc[t]
        combined = (
            mom_weight * signal_portfolio(momentum(close, t), vol_t)
            + rev_weight * signal_portfolio(reversal(close, t), vol_t)
            + CARRY_WEIGHT * signal_portfolio(carry, vol_t)
        )
        gross = float(combined.abs().sum())
        if not gross > 0.0:
            return {}
        target = combined * (GROSS / gross)
        return {ticker: float(target[ticker]) for ticker in self.universe}

    def _timing_weights(
        self,
        close: pd.DataFrame,
        daily: pd.DataFrame,
        vol: pd.DataFrame,
        month_ends: np.ndarray,
    ) -> tuple[float, float]:
        """Momentum and reversal signal weights, gated by the volatility regime at T."""
        equal = (TIMING_WEIGHT / 2.0, TIMING_WEIGHT / 2.0)
        t = len(close) - 1

        full_std = daily.std(ddof=1)
        short_std = daily.rolling(REGIME_VOL_WINDOW, min_periods=REGIME_VOL_WINDOW).std()
        relative = short_std / full_std.where(full_std > 0.0)
        # Position s has s daily returns behind it.
        eligible = month_ends[month_ends >= REGIME_MIN_RETURNS]
        regime_var = pd.Series(
            relative.iloc[eligible].median(axis=1).to_numpy(), index=eligible
        ).dropna()
        if t not in regime_var.index:
            return equal

        low = float(regime_var.quantile(1.0 / 3.0))
        high = float(regime_var.quantile(2.0 / 3.0))
        current = regime(float(regime_var[t]), low, high)

        mom_returns: list[float] = []
        rev_returns: list[float] = []
        for s, following in zip(month_ends[:-1], month_ends[1:]):
            if s < MOM_LONG or s not in regime_var.index:
                continue
            if regime(float(regime_var[s]), low, high) != current:
                continue
            held = (close.iloc[following] / close.iloc[s] - 1.0).fillna(0.0)
            vol_s = vol.iloc[s]
            mom_returns.append(float((signal_portfolio(momentum(close, s), vol_s) * held).sum()))
            rev_returns.append(float((signal_portfolio(reversal(close, s), vol_s) * held).sum()))

        if len(mom_returns) < MIN_REGIME_MONTHS:
            return equal
        mom_score = score(mom_returns)
        rev_score = score(rev_returns)
        total = mom_score + rev_score
        if not total > 0.0:
            return equal
        return TIMING_WEIGHT * mom_score / total, TIMING_WEIGHT * rev_score / total
