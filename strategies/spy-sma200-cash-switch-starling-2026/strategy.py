"""200-day moving average equity-or-cash switch.

Paper: Starling Quantitative Research (2026), "Six-Factor Residual Attribution,
Purged Walk-Forward Validation & Volatility-Parity Risk Governance", Zenodo.
doi:10.5281/zenodo.24222815

Rules (meta.json "rules"):
1. At each session's close, compute the simple arithmetic average of SPY's last
   200 daily adjusted closes, including the current one. Using SPY as the equity
   holding and as the signal series is our choice.
2. If SPY's close is strictly above that average, set SPY's target weight to 1.0.
   Otherwise (at or below, the tie handling being our choice) set it to 0 and
   hold everything in cash. There are no partial positions, shorts or leverage.
3. Check the signal every session (daily checking is our choice) and trade only
   through the engine's next-close execution. Apply no band, confirmation delay,
   minimum holding period or other filter (our choice). The rule is expected to
   be out of the market roughly a quarter of the time (our estimate).

Implementation notes
* The target (1.0 or 0.0) is returned on every session.
* With fewer than 200 closes available, the strategy holds cash.
* The "quarter of the time" figure in rule 3 is an expectation, not a condition,
  so nothing in the code enforces it.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SMA_SESSIONS = 200


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = SMA_SESSIONS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna()
        if len(closes) < SMA_SESSIONS:
            return {TICKER: 0.0}
        sma = float(closes.iloc[-SMA_SESSIONS:].mean())
        close = float(closes.iloc[-1])
        return {TICKER: 1.0 if close > sma else 0.0}
