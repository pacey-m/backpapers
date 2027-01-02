"""Three-speed MACD trend following across futures.

Paper: Pu, X., Roberts, S., Dong, X. and Zohren, S. (2023), "Network Momentum
across Asset Classes", arXiv:2308.11294 (the MACD benchmark strategy).

Rules (meta.json "rules"):
1. Trade the 36 listed futures. Decide on every session using closes up to and
   including that day; trades execute at the next session's close.
2. For each market and each pair of time scales (S, L) = (8, 24), (16, 48) and
   (32, 96), compute MACD = m(S) - m(L), where m(J) is the exponentially weighted
   moving average of daily closing prices with smoothing factor 1/J.
3. Divide each MACD by the standard deviation of that market's closing prices
   over the last 63 sessions. Then divide this normalised series by its own
   standard deviation over the last 252 sessions to get the indicator y.
4. Winsorise each indicator series of each market: limit y to its exponentially
   weighted moving average plus or minus 5 exponentially weighted moving standard
   deviations, both with a half-life of 252 sessions (applying the paper's
   feature winsorisation to this strategy is our reading).
5. For each of the three indicators compute phi(y) = y * exp(-y^2 / 4) / 0.89.
   The market's position signal x is the simple average of the three phi values,
   a number between about -0.96 and +0.96 (positive = long, negative = short).
6. Estimate each market's volatility sigma as the exponentially weighted moving
   standard deviation of its daily returns with a 60-session span, annualised
   with the square root of 252 (the annualisation factor is our choice).
7. The first-layer weight (notional as a fraction of NAV) of market i is
   w_i = x_i * (0.15 / sigma_i) / N, where N is the number of markets with a
   valid signal and volatility on that day.
8. Apply a second volatility scaling to the whole portfolio, targeting 15% a
   year. The first-layer portfolio's daily return on day s is the sum over
   markets of the first-layer weight set at the previous session times the
   market's return on day s. Estimate its volatility from returns up to the
   decision date as an exponentially weighted moving standard deviation with a
   60-session span, annualised with the square root of 252 (our choice of
   estimator). Multiply every first-layer weight by 0.15 divided by this
   volatility.
9. If the sum of absolute weights after this second scaling exceeds 2, scale all
   weights down proportionally so that it equals 2; otherwise leave them
   unchanged (the cap is forced by the engine's limit). No filter or stop is
   applied.

Implementation notes
* expanding = True: the price averages, winsorisation statistics and the
  first-layer return history use every session since the history begins.
* Each market is computed on its own non-missing prices. A market without a
  usable signal and volatility on a day gets weight 0 and is not counted in N.
* Rolling standard deviations need full windows. A zero standard deviation is
  treated as missing.
* The first-layer return history starts on the first day with valid weights at
  the previous session. It is neither scaled nor capped. Until 60 such returns
  exist, or if their volatility is zero, no position is held.
* lookback = 380: about 314 sessions for the first indicator, then 60 returns of
  the first-layer portfolio.
* Weights are re-sent every session (no "no change" band).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SCALES = ((8, 24), (16, 48), (32, 96))
PRICE_STD_WINDOW = 63
SIGNAL_STD_WINDOW = 252
WINSOR_HALFLIFE = 252
WINSOR_WIDTH = 5.0
PHI_SCALE = 0.89
VOL_SPAN = 60
ANNUALISATION = 252
MARKET_TARGET_VOL = 0.15
PORTFOLIO_TARGET_VOL = 0.15
MAX_GROSS = 2.0


def _signals(prices: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Position signal x, annualised volatility and daily returns (gap-free columns)."""
    price_std = prices.rolling(PRICE_STD_WINDOW).std()
    price_std = price_std.where(price_std > 0.0)
    total = 0.0
    for fast, slow in SCALES:
        macd = (prices.ewm(alpha=1.0 / fast, adjust=False).mean()
                - prices.ewm(alpha=1.0 / slow, adjust=False).mean())
        normalised = macd / price_std
        signal_std = normalised.rolling(SIGNAL_STD_WINDOW).std()
        y = normalised / signal_std.where(signal_std > 0.0)

        history = y.ewm(halflife=WINSOR_HALFLIFE)
        centre = history.mean()
        spread = WINSOR_WIDTH * history.std()
        upper = centre + spread
        lower = centre - spread
        y = y.mask(y > upper, upper).mask(y < lower, lower)

        total = total + y * np.exp(-(y ** 2) / 4.0) / PHI_SCALE

    returns = prices.pct_change()
    sigma = returns.ewm(span=VOL_SPAN, min_periods=VOL_SPAN).std() * math.sqrt(ANNUALISATION)
    return total / len(SCALES), sigma.where(sigma > 0.0), returns


class Strategy(BaseStrategy):
    universe = [
        "BZ=F", "CL=F", "NG=F", "RB=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "6A=F", "6B=F", "6C=F", "6E=F", "6J=F", "6M=F", "6S=F",
    ]
    rebalance = "D"
    lookback = 380
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Gap-free markets are computed together, any other on its own prices.
        full = prices.columns[prices.notna().all()]
        parts = [_signals(prices[full])] if len(full) else []
        parts += [_signals(prices[[t]].dropna()) for t in prices.columns.difference(full)]
        x, sigma, returns = (
            pd.concat(frames, axis=1).reindex(index=prices.index, columns=prices.columns)
            for frames in zip(*parts)
        )

        # First layer: every past date, NaN where a market is not valid.
        raw = x * MARKET_TARGET_VOL / sigma
        count = raw.notna().sum(axis=1)
        first = raw.div(count.where(count > 0), axis=0)

        # Second layer: volatility of the first-layer portfolio's past returns.
        portfolio = (first.shift(1) * returns).sum(axis=1)
        portfolio = portfolio[count.shift(1) > 0]
        if len(portfolio) < VOL_SPAN:
            return {}
        daily_vol = portfolio.ewm(span=VOL_SPAN, min_periods=VOL_SPAN).std().iloc[-1]
        portfolio_vol = float(daily_vol) * math.sqrt(ANNUALISATION)
        if not portfolio_vol > 0.0:
            return {}

        target = first.iloc[-1].fillna(0.0) * (PORTFOLIO_TARGET_VOL / portfolio_vol)
        gross = float(target.abs().sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)
        return {t: float(target[t]) for t in self.universe}
