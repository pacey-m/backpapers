"""Two-signal tactical beta: return opportunity minus rising risk.

Paper: Lee, W. (2026), "Fund Manager Beta in Tactical Asset Allocation",
SocArXiv (OSF Preprints). doi:10.31235/osf.io/u8kps_v1

Rules (meta.json "rules"):
1. Markets: ES=F, ZN=F, GC=F, CL=F, HG=F, ZC=F, 6E=F and 6J=F, each given a
   fixed slice of 1/8 of NAV.
2. Decide on the last session of each month, separately for each market, using
   daily closes up to and including that day. Daily returns are simple
   close-to-close returns of the back-adjusted futures series.
3. Return component R: R = 1 if the cumulative return over the last 21 sessions
   (close today divided by the close 21 sessions earlier, minus 1) is strictly
   positive, otherwise R = 0.
4. Risk component K: compute the sample standard deviation of daily returns
   over the last 21 sessions and over the last 252 sessions. K = 1 (risk
   expected to rise or stay high) if the 21-session figure is strictly greater
   than the 252-session figure, otherwise K = 0.
5. The market's tactical exposure is R minus K, which is +1, 0 or -1. Its weight
   is (R - K) / 8 of NAV in notional terms.
6. So a market is held long when its recent return is positive and volatility is
   not elevated, held short when its recent return is not positive and
   volatility is elevated, and left flat in the other two cases. No permanent
   (strategic) long position is added.
7. A market with fewer than 253 closes available gets weight 0; its slice is not
   redistributed. Gross exposure is therefore at most 100% of NAV. Positions are
   held until the next month-end.

Implementation notes
* Each market's NaNs are dropped from its own column before computing signals,
  so "sessions" and "closes available" count that market's valid closes.
* Both standard deviations are sample standard deviations (ddof=1).
* A weight is returned for all eight markets on every decision, including zeros.
  The engine's forced first decision is treated like any other.
* lookback = 260 sessions covers the 253 closes (252 returns) required.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_WINDOW = 21
SHORT_VOL_WINDOW = 21
LONG_VOL_WINDOW = 252
MIN_CLOSES = LONG_VOL_WINDOW + 1
SLICE = 1.0 / 8.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            close = prices[ticker].dropna()
            if len(close) < MIN_CLOSES:
                target[ticker] = 0.0
                continue

            daily = close.pct_change().dropna()
            momentum = close.iloc[-1] / close.iloc[-1 - RETURN_WINDOW] - 1.0
            short_vol = daily.iloc[-SHORT_VOL_WINDOW:].std(ddof=1)
            long_vol = daily.iloc[-LONG_VOL_WINDOW:].std(ddof=1)

            return_signal = 1 if momentum > 0.0 else 0
            risk_signal = 1 if short_vol > long_vol else 0
            target[ticker] = float((return_signal - risk_signal) * SLICE)
        return target
