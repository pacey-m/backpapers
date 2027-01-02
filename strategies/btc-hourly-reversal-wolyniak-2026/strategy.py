"""Hourly Bitcoin reversal with information-ratio threshold selection.

Paper: Wołyniak, J. and Ślepaczuk, R. (2026), "From Forecast Error to Trading
Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly
Bitcoin", arXiv:2612.03609.

Rules (meta.json "rules"):
1. Trade BTC-USD only. Decide at every full hour UTC (24 decisions a day,
   including midnight), using only hourly bars that have finished by then. The
   order fills about one minute later.
2. Signal at decision hour b: e_b = -(C_b / C_{b-1} - 1), the negative of the
   return of the last finished hourly bar, where C is the hourly close.
3. There are 21 candidate thresholds tau, in percent: 0.125, 0.25, 0.5, 0.75, 1,
   1.5, 2, 2.5, 3, 4, 5, 7, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5 and 30. For
   each, the candidate position is +1 if e_b > tau, -1 if e_b < -tau, and 0 if
   |e_b| <= tau.
4. A nonzero position is allowed only if the last 512 hourly bars, ending with
   bar b, are consecutive calendar hours with none missing. Otherwise every
   candidate, and therefore the strategy, is flat for that hour.
5. Each candidate threshold has its own hypothetical account that starts flat.
   Its net return for the hour following decision s is
   R_s = (1 - 0.001 * |p_s - p_{s-1}|) * (1 + p_s * (C_{s+1}/C_s - 1)) - 1,
   where p is that candidate's position. The 0.001 is part of the authors'
   scoring of thresholds (10 basis points per unit of position change; a direct
   reversal counts two units). Hours with a flat position are rows too.
6. At decision b, score each candidate over at most the 8,760 most recent rows
   that end with row s = b-2. The return ending at the current hour (row b-1)
   and the current row are left out. If fewer rows exist, use all of them.
7. Score = ARC / ASD, with Y = 8765.82 and n the number of rows:
   ARC = exp((Y/n) * sum of log(1 + R_s)) - 1, and
   ASD = sqrt(Y) * sample standard deviation of R_s (divisor n-1).
8. Cash has a score of 0. A threshold can replace cash only if its score is
   finite and its ARC is positive. Choose cash if fewer than 24 rows exist, and
   exclude any candidate whose return volatility is zero or undefined. Take the
   highest score. Among thresholds tied at the same positive score, take the
   largest threshold; cash wins a tie at zero.
9. Target weight = the position (+1, 0 or -1) that the chosen threshold gives
   for the current e_b, or 0 if cash is chosen. Positions are re-decided every
   hour with no minimum holding period and no stop. If the target equals the
   position already held, make no trade.

Implementation notes
* Bars are 60-minute bars. The hypothetical accounts are marked at hourly
  closes. The midnight decision is the engine's "close" decision.
* Rows are available bars. The first row is the first bar with 512 bars of
  history; a later ineligible bar is a row with p = 0. Missing hours are found
  from the timestamps and never filled, so a return across a gap is the full
  price change to the next available bar.
* If the bar ending at the decision hour is missing, the 512-bar requirement
  fails and the target is flat.
* All histories are rebuilt from the bar window at each call. lookback = 9300
  covers 8,760 rows, the 512-bar context and the extra rows at both ends.
* Scores within a relative difference of 1e-12 count as tied. A candidate whose
  returns are all identical has zero volatility and is excluded.
* If |e_b| does not exceed the smallest threshold, every candidate is flat, so
  the scoring is skipped.
* The held position is compared by its sign, so drift is never rebalanced.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
THRESHOLDS = np.array(
    [0.125, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0,
     7.0, 10.0, 12.5, 15.0, 17.5, 20.0, 22.5, 25.0, 27.5, 30.0]
) / 100.0
CONTEXT_BARS = 512
SCORE_ROWS = 8760
MIN_ROWS = 24
HOURS_PER_YEAR = 8765.82
SCORING_COST = 0.001
TIE_TOLERANCE = 1e-12


def _target(prices: pd.DataFrame, now: pd.Timestamp | None) -> float:
    """Position (+1, 0 or -1) wanted at the decision, from the hourly closes."""
    close = prices[TICKER].to_numpy(dtype=float)
    valid = np.isfinite(close) & (close > 0.0)
    close = close[valid]
    n = close.size
    if n < CONTEXT_BARS:
        return 0.0

    # The bar ending at the decision hour must exist.
    if now is not None:
        last_bar = prices.index[np.flatnonzero(valid)[-1]]
        if now - last_bar >= pd.Timedelta(hours=1):
            return 0.0

    signal_now = -(close[-1] / close[-2] - 1.0)
    if abs(signal_now) <= THRESHOLDS[0]:
        return 0.0

    times = prices.index.values[valid]
    one_hour = np.diff(times) == np.timedelta64(1, "h")
    if not one_hour[-(CONTEXT_BARS - 1):].all():
        return 0.0

    # Rows s = first ... last, where last = b - 2.
    last = n - 3
    first = max(CONTEXT_BARS - 1, last - SCORE_ROWS + 1)
    rows = last - first + 1
    if rows < MIN_ROWS:
        return 0.0

    # A bar is eligible if the 512 bars ending with it are consecutive hours.
    breaks = np.concatenate(([0], np.cumsum(~one_hour)))
    eligible = np.zeros(n, dtype=bool)
    eligible[CONTEXT_BARS - 1:] = breaks[CONTEXT_BARS - 1:] == breaks[:n - CONTEXT_BARS + 1]

    signal = np.zeros(n)
    signal[1:] = -(close[1:] / close[:-1] - 1.0)
    signal = np.where(eligible, signal, 0.0)

    # Candidate positions for s = first - 1 ... last (one row per threshold).
    window = signal[first - 1:last + 1]
    positions = np.where(np.abs(window) > THRESHOLDS[:, None], np.sign(window), 0.0)
    forward = close[first + 1:last + 2] / close[first:last + 1] - 1.0
    turnover = np.abs(np.diff(positions, axis=1))
    returns = (1.0 - SCORING_COST * turnover) * (1.0 + positions[:, 1:] * forward) - 1.0

    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        arc = np.expm1(HOURS_PER_YEAR * np.log1p(returns).mean(axis=1))
        asd = np.sqrt(HOURS_PER_YEAR) * returns.std(axis=1, ddof=1)
        score = arc / asd

    varies = returns.max(axis=1) > returns.min(axis=1)
    allowed = varies & (asd > 0.0) & np.isfinite(score) & (arc > 0.0)
    if not allowed.any():
        return 0.0

    best = score[allowed].max()
    tied = allowed & (score >= best * (1.0 - TIE_TOLERANCE))
    chosen = np.flatnonzero(tied)[-1]  # thresholds ascend: the largest tied one
    if abs(signal_now) <= THRESHOLDS[chosen]:
        return 0.0
    return float(np.sign(signal_now))


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    bar = "60Min"
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    lookback = 9300
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = _target(prices, ctx.time)
        held = float(np.sign(ctx.holdings.get(TICKER, 0.0)))
        if target == held:
            return None
        return {TICKER: target}
