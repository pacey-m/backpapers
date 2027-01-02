"""Crypto time-series momentum from normalised EMA crossovers.

Paper: Gbadebo, A. D. (2026), "Momentum Trading in Cryptocurrencies: A Comparative
Study of Time-Series and Cross-Sectional Strategies", Buhalterinės apskaitos teorija
ir praktika 33. doi:10.15388/batp.2026.1

Rules (meta.json "rules"):
1. Universe: BTC, ETH, LTC, XRP, BNB, ADA, DOGE and SOL against USD, using daily
   closes on every calendar day. A missing close is filled with the previous one when
   the gap is shorter than three days; after a longer gap a coin gets zero weight
   while its close is missing (our choice).
2. For each coin, compute exponential moving averages of the close for the three
   short/long length pairs (8, 24), (16, 48) and (32, 96) days. An average of length L
   follows EMA_t = (1 - lambda) * close_t + lambda * EMA_(t-1) with
   lambda = exp(-1/L), started at the coin's first available close (our choice).
3. For each pair k, the raw signal x_k is the short-length EMA minus the long-length
   EMA.
4. Normalise each raw signal: y_k(t) = x_k(t) divided by the standard deviation of x_k
   over the last 30 days, including day t (sample standard deviation, our choice).
5. Smooth each normalised signal with a second exponential moving average of the same
   recursive form: z_k = EMA of y_k with length 24, 48 and 96 days for the three pairs
   (our choice of the long length of each pair; the paper only indicates 96 days for
   the longest).
6. Bound each smoothed signal with u_k = tanh(alpha * z_k), with alpha = 1 (our
   choice), and average the three u_k with equal weights to get the composite u.
7. Standardise the composite: S(t) = u(t) divided by the standard deviation of u over
   the last 30 days, including day t. If that deviation is zero, S takes the sign of u
   with size 1 (our choice).
8. Time-series portfolio: the weight of each coin is its own S divided by 8, with S
   first clipped to the range -1 to +1 (the clipping is our choice, to keep the paper's
   limit of at most 1/8 per coin and gross exposure of at most 1). Positive weights are
   long, negative weights short, and unused capital stays in cash.
9. Rebalance every day using closes up to the decision day, with the trade made at the
   next day's close. A coin's signal is valid only after 223 daily closes, and no
   position is taken in any coin until all eight have valid signals.

Implementation notes
* The averages are recursive, so the strategy uses all past data (expanding = True).
  The engine starts that history on the first day on which all eight coins are priced,
  so each coin's "first available close" is its first close in that history. For the
  older coins this is later than their listing.
* Gaps are forward-filled for at most 2 days. Whether a gap will be long is not known
  while it is running, so its first 2 days are filled and the coin gets zero weight
  from the third day. Days still missing are left out of that coin's series.
* Filled days count towards the 223 closes.
* If x_k has zero standard deviation, y_k is 0. A standard deviation of u below 1e-12
  counts as zero (tanh can saturate, leaving u constant).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LENGTH_PAIRS = ((8, 24), (16, 48), (32, 96))
STD_WINDOW = 30
ALPHA = 1.0
MIN_CLOSES = 223
FILL_LIMIT = 2
N_COINS = 8
ZERO_STD = 1e-12


def _ema(series: pd.Series, length: int) -> pd.Series:
    return series.ewm(alpha=1.0 - math.exp(-1.0 / length), adjust=False).mean()


def _signal(close: pd.Series) -> float:
    """Standardised composite S on the last day of ``close`` (not yet clipped)."""
    bounded = []
    for short_length, long_length in LENGTH_PAIRS:
        x = _ema(close, short_length) - _ema(close, long_length)
        x_std = x.rolling(STD_WINDOW).std()
        y = (x / x_std).mask(x_std == 0.0, 0.0)
        z = _ema(y, long_length)
        bounded.append(np.tanh(ALPHA * z))
    u = sum(bounded) / len(bounded)
    recent = u.iloc[-STD_WINDOW:].to_numpy()
    last = float(recent[-1])
    u_std = float(np.std(recent, ddof=1))
    if u_std < ZERO_STD:
        return float(np.sign(last))
    return last / u_std


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "BNB-USD", "ADA-USD", "DOGE-USD", "SOL-USD"]
    rebalance = "D"
    lookback = MIN_CLOSES
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices.ffill(limit=FILL_LIMIT)
        target = {coin: 0.0 for coin in self.universe}
        if any(int(filled[coin].count()) < MIN_CLOSES for coin in self.universe):
            return target

        for coin in self.universe:
            series = filled[coin]
            if pd.isna(series.iloc[-1]):
                continue
            s = _signal(series.dropna())
            if math.isfinite(s):
                target[coin] = min(max(s, -1.0), 1.0) / N_COINS
        return target
