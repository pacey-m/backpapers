"""Donchian 20/10 channel breakout on multi-asset futures.

Paper: Kalwar, M. A. (2026), "Simple Rule-Based Trading Strategies on Bitcoin and
Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and
Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot", Zenodo.
doi:10.5281/zenodo.24689182

Rules (meta.json "rules"):
1. Trade thirteen futures: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F,
   ZS=F, LE=F, 6E=F, 6J=F. Decide after every session's close, using daily closes
   only.
2. For each market and each session t, the entry channel is the highest and lowest
   close of the 20 sessions before t (t excluded). The exit channel is the highest
   and lowest close of the 10 sessions before t (t excluded).
3. Each market has a state of long (+1), short (-1) or flat (0), updated in date
   order. A long position is closed if the close at t is strictly below the
   10-session low. A short position is closed if the close at t is strictly above
   the 10-session high.
4. After any exit at t, or if already flat, open a long if the close at t is
   strictly above the 20-session high, or a short if it is strictly below the
   20-session low. A position can therefore reverse on the same day. Otherwise the
   state is unchanged.
5. Volatility of each market is the standard deviation of its last 60 daily
   returns, multiplied by the square root of 252.
6. Target weight (notional as a fraction of NAV) of each market =
   state x (0.20 / volatility) / 13. Flat markets get 0, and their share is not
   redistributed to other markets.
7. Cap the absolute weight of any one market at 0.50. Then, if the sum of absolute
   weights exceeds 2.0, scale all weights down proportionally so that it equals 2.0.
8. Recompute and return the target weights every session. There is no separate
   price stop: the 10-session opposite channel is the only exit.

Implementation notes
* Stateless: on each call every market's state is rebuilt by walking through the
  price window in date order, starting flat at the first session that has 20 prior
  closes. Stored positions are not used.
* lookback = 260 sessions, which is long enough for the rebuilt state to settle.
* Each market's missing values are dropped first, so all windows count that
  market's own observations.
* A market with fewer than 61 valid prices, zero or non-finite volatility, or no
  price on the decision date gets weight 0.
* The standard deviation is the sample standard deviation (ddof = 1).
* The divisor is always 13. The per-market cap is applied before the gross cap.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_WINDOW = 20
EXIT_WINDOW = 10
VOL_WINDOW = 60
ANNUALISATION = 252
TARGET_VOL = 0.20
N_MARKETS = 13
MAX_WEIGHT = 0.50
MAX_GROSS = 2.0


def channel_state(close: pd.Series) -> int:
    """State (+1, -1 or 0) at the last close, walking forward from flat."""
    prior = close.shift(1)
    entry_high = prior.rolling(ENTRY_WINDOW).max().to_numpy()
    entry_low = prior.rolling(ENTRY_WINDOW).min().to_numpy()
    exit_high = prior.rolling(EXIT_WINDOW).max().to_numpy()
    exit_low = prior.rolling(EXIT_WINDOW).min().to_numpy()
    values = close.to_numpy()

    state = 0
    for i in range(ENTRY_WINDOW, len(values)):
        price = values[i]
        if state == 1 and price < exit_low[i]:
            state = 0
        elif state == -1 and price > exit_high[i]:
            state = 0
        if state == 0:
            if price > entry_high[i]:
                state = 1
            elif price < entry_low[i]:
                state = -1
    return state


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F",
    ]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for ticker in self.universe:
            targets[ticker] = 0.0
            column = prices[ticker]
            close = column.dropna()
            if pd.isna(column.iloc[-1]) or len(close) < VOL_WINDOW + 1:
                continue

            returns = close.pct_change().iloc[-VOL_WINDOW:]
            vol = float(returns.std()) * math.sqrt(ANNUALISATION)
            if not np.isfinite(vol) or vol <= 0.0:
                continue

            state = channel_state(close)
            if state == 0:
                continue

            raw = state * (TARGET_VOL / vol) / N_MARKETS
            targets[ticker] = float(max(-MAX_WEIGHT, min(MAX_WEIGHT, raw)))

        gross = sum(abs(w) for w in targets.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            targets = {t: w * scale for t, w in targets.items()}
        return targets
