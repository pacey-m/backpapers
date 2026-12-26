"""Volatility-regime gating of stock signals, hedged against equal weight.

Paper: Wang, Y. and Fan, M. (2026), "Multi-Agent Quantitative Investment
Strategies", Preprints.org. doi:10.20944/preprints202611.3057.v1

Rules (meta.json "rules"):
1. Rebalance at the last session of each month. All calculations use only closes
   up to and including that date, for the S&P 500 members provided on that date.
2. Define three signals ("agents") for each stock at a month-end, using session
   offsets from that month-end t. Momentum: P[t-21] / P[t-252] - 1. Short-term
   reversal: -(P[t] / P[t-21] - 1). Low volatility: minus the standard deviation
   of the last 126 daily returns.
3. A stock is eligible at a month-end if it has a price at t, t-21 and t-252 and
   at least 120 daily returns in the last 126 sessions. SPY is never part of the
   stock cross-section.
4. At each month-end, turn each signal into a cross-sectional percentile rank
   among eligible stocks (higher is better) and subtract 0.5.
5. Volatility regime at a month-end: compute SPY's 21-session standard deviation
   of daily returns. Compare it with the 33.3rd and 66.7th percentiles of that
   21-session measure over the trailing 252 sessions ending at that date (use
   whatever is available, at least 126 values). Below the lower percentile is
   'low', above the upper one is 'high', otherwise 'middle'.
6. Signal effectiveness history: for every past month-end k in the price window
   that has at least 252 earlier sessions and whose following month-end is no
   later than the decision date, compute each signal's rank information
   coefficient. This is the correlation between the signal's cross-sectional
   ranks at k and the ranks of stock returns from k to the next month-end.
   Record the regime at k as it would have been measured at k.
7. Gating: take the past months whose regime equals the current regime. Each
   signal's gate weight is the positive part of its mean information coefficient
   over those months, divided by the sum of the positive parts across the three
   signals.
8. If there are fewer than 3 past months in the current regime, or none of the
   three means is positive, give each signal a gate weight of one third.
9. Each eligible stock's composite score is the gate-weighted sum of its three
   centred ranks at the decision date.
10. Long leg: the top 20% of eligible stocks by composite score, equally
    weighted, with total weight +100% of NAV.
11. Short leg: every eligible stock, equally weighted, with total weight -100% of
    NAV. Net the two legs per stock, so gross exposure is about 160% and net
    exposure is zero. SPY's weight is always 0.

Implementation notes
* Month-ends are the last session of each calendar month in the window. The
  decision date counts as a month-end (this also covers the engine's one forced
  initial decision, which is not a true month-end).
* Daily returns are not forward-filled: a missing price gives a missing return.
* The information coefficient is a Spearman correlation (Pearson correlation of
  ranks) over stocks that are eligible at k and have prices at k and the next
  month-end. Months with fewer than 50 such stocks are skipped and do not count
  towards the 3 months of rule 8.
* The long leg holds ceil(N / 5) of the N eligible stocks; ties are broken by
  ticker order. With fewer than 50 eligible stocks nothing is held.
* lookback = 500 sessions, about the most the index price history allows.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

REGIME_TICKER = "SPY"
MOM_WINDOW = 252
SKIP = 21
VOL_WINDOW = 126
MIN_RETURNS = 120
REGIME_VOL_WINDOW = 21
REGIME_HISTORY = 252
REGIME_MIN_VALUES = 126
LOW_QUANTILE = 0.333
HIGH_QUANTILE = 0.667
MIN_REGIME_MONTHS = 3
MIN_STOCKS = 50
LONG_BUCKETS = 5  # top fifth
SIGNALS = ["momentum", "reversal", "low_vol"]


def _centred_ranks(prices: pd.DataFrame, returns: pd.DataFrame, i: int) -> pd.DataFrame:
    """Centred percentile ranks of the three signals for stocks eligible at row i."""
    now_px = prices.iloc[i]
    skip_px = prices.iloc[i - SKIP]
    old_px = prices.iloc[i - MOM_WINDOW]
    recent = returns.iloc[i - VOL_WINDOW + 1 : i + 1]
    eligible = (
        now_px.notna()
        & skip_px.notna()
        & old_px.notna()
        & (recent.count() >= MIN_RETURNS)
    )
    signals = pd.DataFrame(
        {
            "momentum": skip_px / old_px - 1.0,
            "reversal": -(now_px / skip_px - 1.0),
            "low_vol": -recent.std(),
        }
    )
    return signals.loc[eligible].rank(pct=True) - 0.5


def _regime(spy_vol: pd.Series, i: int) -> str | None:
    """Volatility regime at row i, using only values up to row i."""
    history = spy_vol.iloc[max(0, i - REGIME_HISTORY + 1) : i + 1].dropna()
    current = spy_vol.iloc[i]
    if len(history) < REGIME_MIN_VALUES or pd.isna(current):
        return None
    if current < history.quantile(LOW_QUANTILE):
        return "low"
    if current > history.quantile(HIGH_QUANTILE):
        return "high"
    return "middle"


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = len(prices) - 1
        if last < MOM_WINDOW:
            return {}

        stocks = prices.drop(columns=REGIME_TICKER)
        returns = stocks / stocks.shift(1) - 1.0

        current_ranks = _centred_ranks(stocks, returns, last)
        if len(current_ranks) < MIN_STOCKS:
            return {}

        gates = self._gate_weights(prices[REGIME_TICKER], stocks, returns)
        score = (current_ranks[SIGNALS] * gates).sum(axis=1)

        ordered = score.sort_index().sort_values(ascending=False, kind="stable")
        n_stocks = len(ordered)
        n_long = math.ceil(n_stocks / LONG_BUCKETS)
        short_weight = -1.0 / n_stocks
        long_weight = 1.0 / n_long + short_weight

        longs = set(ordered.index[:n_long])
        return {t: float(long_weight if t in longs else short_weight) for t in ordered.index}

    def _gate_weights(
        self, spy: pd.Series, stocks: pd.DataFrame, returns: pd.DataFrame
    ) -> pd.Series:
        """Gate weight of each signal, learned from past months in the current regime."""
        equal = pd.Series(1.0 / len(SIGNALS), index=SIGNALS)

        spy_vol = (spy / spy.shift(1) - 1.0).rolling(REGIME_VOL_WINDOW).std()
        current_regime = _regime(spy_vol, len(spy) - 1)
        if current_regime is None:
            return equal

        month_ends = np.flatnonzero(~stocks.index.to_period("M").duplicated(keep="last"))
        coefficients: list[pd.Series] = []
        for k, following in zip(month_ends[:-1], month_ends[1:]):
            if k < MOM_WINDOW or _regime(spy_vol, k) != current_regime:
                continue
            ranks = _centred_ranks(stocks, returns, k)
            forward = (stocks.iloc[following] / stocks.iloc[k] - 1.0).reindex(ranks.index).dropna()
            if len(forward) < MIN_STOCKS:
                continue
            coefficients.append(ranks.loc[forward.index].rank().corrwith(forward.rank()))

        if len(coefficients) < MIN_REGIME_MONTHS:
            return equal
        positive = pd.DataFrame(coefficients)[SIGNALS].mean().clip(lower=0.0).fillna(0.0)
        total = float(positive.sum())
        if total <= 0.0:
            return equal
        return positive / total
