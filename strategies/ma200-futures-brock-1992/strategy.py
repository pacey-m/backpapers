"""200-day moving average rule on non-equity futures.

Paper: Brock, W., Lakonishok, J. and LeBaron, B. D. (1992), "Simple Technical
Trading Rules and the Stochastic Properties of Stock Returns", The Journal of
Finance 47(5), 1731-1764. doi:10.1111/j.1540-6261.1992.tb04681.x

Rules (meta.json "rules"):
1. Universe: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F,
   6B=F and 6A=F (13 markets). Decide at every daily close.
2. For each market, take the latest back-adjusted close P and the 200-day simple
   moving average MA, which is the mean of the last 200 daily closes including
   today's. The short average is 1 day, i.e. P itself.
3. Signal s = +1 (long) if P > 1.01 x MA. Signal s = -1 (short) if P < 0.99 x MA.
   Otherwise (inside the 1% band, boundaries included) s = 0 and the market is
   flat. The signal depends only on today's values; a previous position is not
   carried into the band.
4. Volatility: sigma is the sample standard deviation of the last 60 daily simple
   returns of the market, multiplied by the square root of 252.
5. Weight of each market = s x (1/13) x (0.10 / sigma), as notional exposure in
   fractions of NAV. The 1/13 slice is fixed: slices of flat or unavailable
   markets are not given to other markets.
6. Cap: the absolute weight of any single market is at most 0.30. Then, if the
   sum of absolute weights exceeds 2, scale all weights down proportionally so
   that the sum equals 2.
7. A market with fewer than 200 closes, or with a missing or zero volatility
   estimate, gets weight 0. Capital not used as margin earns nothing.

Implementation notes
* MA and returns use each market's own non-missing closes. If a market has no
  price on the decision date, its last available close is P.
* lookback = 260 sessions leaves room for missing closes within the 200 needed.
* As specified in the extraction notes, a market with a zero or negative close
  in its 200-close window gets weight 0.
* Every market gets a weight on every call (0 when flat), so positions are reset
  to their targets daily.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MA_WINDOW = 200
BAND = 0.01
VOL_WINDOW = 60
ANNUAL_SESSIONS = 252
TARGET_VOL = 0.10
MAX_MARKET_WEIGHT = 0.30
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F",
        "ZS=F", "LE=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        slice_size = 1.0 / len(self.universe)
        targets = {ticker: 0.0 for ticker in self.universe}

        for ticker in self.universe:
            closes = prices[ticker].dropna()
            if len(closes) < MA_WINDOW:
                continue
            window = closes.iloc[-MA_WINDOW:]
            if (window <= 0.0).any():
                continue

            last = float(window.iloc[-1])
            average = float(window.mean())
            if last > (1.0 + BAND) * average:
                signal = 1.0
            elif last < (1.0 - BAND) * average:
                signal = -1.0
            else:
                continue

            returns = window.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
            sigma = float(returns.std(ddof=1)) * math.sqrt(ANNUAL_SESSIONS)
            if not math.isfinite(sigma) or sigma <= 0.0:
                continue

            weight = slice_size * TARGET_VOL / sigma
            targets[ticker] = signal * min(weight, MAX_MARKET_WEIGHT)

        gross = sum(abs(w) for w in targets.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            targets = {ticker: w * scale for ticker, w in targets.items()}

        return targets
