"""Crypto cross-sectional momentum: long the top three, short the bottom three on EMA signals.

Paper: Gbadebo, A. D. (2026), "Momentum Trading in Cryptocurrencies: A Comparative
Study of Time-Series and Cross-Sectional Strategies", Buhalterinės apskaitos teorija
ir praktika 33. doi:10.15388/batp.2026.1

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, LTC-USD, XRP-USD, BNB-USD, ADA-USD, DOGE-USD and
   SOL-USD, using daily closes on the 24/7 crypto calendar. A missing close is
   forward-filled for at most 2 consecutive days; longer gaps are left out of that
   coin's series.
2. For each coin, compute exponential moving averages of the close as
   EMA_t = (1 - lambda) * P_t + lambda * EMA_(t-1), with lambda = exp(-1/L), starting
   at the coin's first available close (our choice of starting value). For the three
   pairs (8, 24), (16, 48) and (32, 96), take x_k = short EMA minus long EMA.
3. Normalise each spread: y_k = x_k divided by the standard deviation of x_k over the
   last 30 daily values, today included (sample standard deviation, our choice).
4. Smooth each normalised spread with a second exponential average of the same
   recursive form, z_k = EMA of y_k with lambda = exp(-1/n_k), where n_k = 24, 48 and
   96 for the three pairs.
5. Bound each component as u_k = tanh(alpha * z_k) with alpha = 1, and take the
   composite u as the equal-weight average of the three u_k.
6. The signal of each coin is S = u divided by the standard deviation of u over the
   last 30 daily values, today included (sample standard deviation).
7. Stay fully in cash until all eight coins have a valid signal at the same time, which
   requires at least 223 daily closes for each coin.
8. Each day rank the eight coins by S. Give the three highest a weight of +1/6 each and
   the three lowest -1/6 each, whatever the sign of their S; the middle two get zero.
   Ties are broken by the higher u, then alphabetically by ticker.
9. Decide every day on that day's close and trade at the next day's close, resetting
   the six positions to exactly 1/6 of capital each (gross exposure 1, net exposure 0).

Implementation notes
* All history up to the decision date is used (expanding = True). The engine's history
  begins on the first day on which all eight coins are priced, so "the coin's first
  available close" (rule 2) is its first close in that window, also for older coins.
* A gap longer than 2 days has its first 2 days forward-filled and the rest dropped.
  Averages and rolling windows run over the coin's remaining closes.
* A zero standard deviation of x_k makes y_k missing; z_k starts at the first valid y_k.
* The standard deviation of u is floored at 1e-12 (tanh can saturate), so S keeps the
  sign of u.
* A coin is valid when it has a close on the decision date (after the forward fill), at
  least 223 closes and a finite S. Otherwise the whole portfolio is in cash.
* The full weight vector is returned every day, which resets the positions (rule 9).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# (short EMA length, long EMA length, smoothing length of the normalised spread)
COMPONENTS = ((8, 24, 24), (16, 48, 48), (32, 96, 96))
STD_WINDOW = 30
ALPHA = 1.0
STD_FLOOR = 1e-12
MAX_FILL = 2
MIN_CLOSES = 223
LEG_SIZE = 3
POSITION = 1.0 / 6.0


def _ema(series: pd.Series, length: int) -> pd.Series:
    return series.ewm(alpha=1.0 - math.exp(-1.0 / length), adjust=False).mean()


def _signal(close: pd.Series) -> tuple[float, float] | None:
    """(S, u) on the last date of ``close``, or None if S is not available."""
    parts = []
    for short, long, smooth in COMPONENTS:
        spread = _ema(close, short) - _ema(close, long)
        std = spread.rolling(STD_WINDOW).std()
        normalised = spread / std.where(std > 0.0)
        parts.append(np.tanh(ALPHA * _ema(normalised, smooth)))
    composite = sum(parts) / len(parts)
    tail = composite.to_numpy()[-STD_WINDOW:]
    if len(tail) < STD_WINDOW or not np.isfinite(tail).all():
        return None
    u = float(tail[-1])
    s = u / max(float(np.std(tail, ddof=1)), STD_FLOOR)
    if not math.isfinite(s):
        return None
    return s, u


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "BNB-USD", "ADA-USD", "DOGE-USD", "SOL-USD"]
    rebalance = "D"
    lookback = MIN_CLOSES
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {ticker: 0.0 for ticker in self.universe}
        today = prices.index[-1]
        ranking: list[tuple[float, float, str]] = []
        for ticker in self.universe:
            close = prices[ticker].ffill(limit=MAX_FILL).dropna()
            if len(close) < MIN_CLOSES or close.index[-1] != today:
                return cash
            signal = _signal(close)
            if signal is None:
                return cash
            s, u = signal
            # Negated so that an ascending sort gives highest S, then highest u, then ticker.
            ranking.append((-s, -u, ticker))

        ordered = [ticker for _, _, ticker in sorted(ranking)]
        target = dict(cash)
        for ticker in ordered[:LEG_SIZE]:
            target[ticker] = POSITION
        for ticker in ordered[-LEG_SIZE:]:
            target[ticker] = -POSITION
        return target
