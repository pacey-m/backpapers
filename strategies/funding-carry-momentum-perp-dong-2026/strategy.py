"""Crypto cross-sectional momentum (7/14/28-day ranks, seven overlapping tranches).

Paper: Dong, X. (2026), "Carry and Momentum in Cryptocurrency Perpetual Futures:
Funding Crowding, Structural Regimes, and Multi-Factor Portfolio Construction
(2020-2026)", Zenodo. doi:10.5281/zenodo.25529039

Rules (meta.json "rules"):
1. Every day (UTC close of day d), a coin is eligible if it has a close on day d,
   has at least 20 days with a close among the 30 calendar days d-29 to d, and
   has a close 7, 14 and 28 days before d. All eligible coins in the fixed list
   form the universe (our choice: no volume ranking).
2. For each eligible coin compute three cumulative returns:
   close(d)/close(d-k) - 1 for k = 7, 14 and 28 days.
3. For each of the three horizons, rank the eligible coins cross-sectionally with
   tied values given their average rank, and map the ranks linearly to [-1, +1],
   the highest return being +1. The momentum score is the simple average of the
   three scaled ranks, rounded to 12 decimals.
4. The long leg is the top 25% of eligible coins by score and the short leg the
   bottom 25%, equal-weighted within each leg: +50% of NAV in total long and -50%
   in total short. With N eligible coins each leg has 0.25*N slots (a fractional
   last slot gets a fractional weight, our choice); coins tied in score at the
   cutoff share the remaining slots equally.
5. Use seven overlapping tranches held 7 days each: today's target is the simple
   average of the seven quartile portfolios formed from the signals of days d,
   d-1, ..., d-6, each computed with its own day's eligible universe. Opposite
   positions in the same coin net out.
6. Rescale the averaged weights each day so that the long positions sum to exactly
   +50% and the short positions to exactly -50% of NAV (100% gross, dollar
   neutral), and rebalance daily to these targets.

Implementation notes
* The crypto calendar has one row per UTC day, so row offsets are calendar days.
  Missing closes are never forward-filled.
* A day with fewer than 4 eligible coins (less than one whole slot per leg)
  contributes a tranche of zeros, which still counts in the average of seven.
* A coin with no close on day d gets weight 0 before rescaling, even if earlier
  tranches held it.
* If either side is empty after netting, nothing is held.
* Netted weights below 1e-12 in size are rounding residue and are set to 0.
* lookback = 36 days: the oldest tranche (d-6) needs the 30 days back to d-35.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZONS = (7, 14, 28)
ACTIVITY_WINDOW = 30
MIN_ACTIVE_DAYS = 20
MIN_COINS = 4
LEG_FRACTION = 0.25
LEG_WEIGHT = 0.50
TRANCHES = 7
SCORE_DECIMALS = 12
ZERO_TOL = 1e-12


def _leg_slots(score: np.ndarray, slots: float) -> np.ndarray:
    """Slots given to each coin, filling from the highest score; ties share."""
    taken = np.zeros(len(score))
    remaining = slots
    for value in np.unique(score)[::-1]:
        group = score == value
        size = int(group.sum())
        if size <= remaining:
            taken[group] = 1.0
            remaining -= size
        else:
            taken[group] = remaining / size
            remaining = 0.0
        if remaining <= 0.0:
            break
    return taken


def _quartile_portfolio(close: np.ndarray, day: int) -> np.ndarray:
    """Long-short quartile weights from the signals of row ``day`` of ``close``."""
    portfolio = np.zeros(close.shape[1])
    if day < max(HORIZONS):
        return portfolio

    now = close[day]
    window = close[max(0, day - ACTIVITY_WINDOW + 1): day + 1]
    eligible = np.isfinite(now) & (np.isfinite(window).sum(axis=0) >= MIN_ACTIVE_DAYS)
    for k in HORIZONS:
        eligible &= np.isfinite(close[day - k])

    coins = np.flatnonzero(eligible)
    n = len(coins)
    if n < MIN_COINS:
        return portfolio

    score = np.zeros(n)
    for k in HORIZONS:
        returns = now[coins] / close[day - k, coins] - 1.0
        rank = pd.Series(returns).rank(method="average").to_numpy()
        score += 2.0 * (rank - 1.0) / (n - 1) - 1.0
    score = np.round(score / len(HORIZONS), SCORE_DECIMALS)

    slots = LEG_FRACTION * n
    longs = _leg_slots(score, slots)
    shorts = _leg_slots(-score, slots)
    portfolio[coins] = (longs - shorts) / slots * LEG_WEIGHT
    return portfolio


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "BCH-USD", "LTC-USD", "ADA-USD",
        "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
        "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD", "XTZ-USD",
        "QTUM-USD", "BAT-USD", "ZRX-USD", "OMG-USD", "WAVES-USD", "XEM-USD",
    ]
    rebalance = "D"
    lookback = 36

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.reindex(columns=self.universe).to_numpy(dtype=float)
        last = len(close) - 1

        target = np.zeros(len(self.universe))
        for lag in range(TRANCHES):
            target += _quartile_portfolio(close, last - lag)
        target /= TRANCHES

        target[~np.isfinite(close[last])] = 0.0
        target[np.abs(target) < ZERO_TOL] = 0.0

        long_total = float(target[target > 0.0].sum())
        short_total = float(-target[target < 0.0].sum())
        if long_total <= 0.0 or short_total <= 0.0:
            return {}

        scaled = np.where(
            target > 0.0,
            target * (LEG_WEIGHT / long_total),
            target * (LEG_WEIGHT / short_total),
        )
        return {ticker: float(w) for ticker, w in zip(self.universe, scaled)}
