"""SPY 200-day moving average cash switch.

Paper: Starling Quantitative Research (2026), "Six-Factor Residual Attribution,
Purged Walk-Forward Validation & Volatility-Parity Risk Governance", Zenodo.
doi:10.5281/zenodo.24222815 (citation not verified; implemented from the abstract)

Rules (meta.json "rules"):
1. Universe: SPY only.
2. On every session, compute the simple moving average of SPY's last 200
   adjusted daily closes, including the current session's close.
3. If the current SPY close is strictly above this 200-session average, the
   target weight of SPY is 1.0 (100% of NAV).
4. Otherwise, the target weight of SPY is 0 and the whole portfolio is held in
   cash, which earns nothing.
5. Return the new target only when the signal changes state; otherwise return
   no change. Trades execute at the next session's close under the engine's
   standard rules.
6. No leverage, no short positions, no partial weights.

Implementation notes
* The current state is read from ctx.holdings: any positive SPY holding counts
  as "invested". Holdings drift with price, but the weight is never trimmed back
  to exactly 1.0 between signal changes; a kept position stays untouched.
* "Signal changes state" is read as: the target state (invested or in cash)
  differs from the state actually held. If they agree, return None (no trade).
  On the first decision with no holding and a cash signal this also returns
  None, which is the same as a 0 weight.
* Fewer than 200 valid closes in the window means no signal: the target is
  cash (no position). With lookback = 200 the engine's warm-up normally fills
  the window, so this is only a safeguard.
* The signal is checked on daily closes only.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SMA_SESSIONS = 200
FULL_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = SMA_SESSIONS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna()
        if len(closes) < SMA_SESSIONS:
            want_invested = False
        else:
            window = closes.iloc[-SMA_SESSIONS:]
            sma = float(window.mean())
            close = float(window.iloc[-1])
            want_invested = close > sma

        is_invested = float(ctx.holdings.get(TICKER, 0.0)) > 0.0
        if want_invested == is_invested:
            return None
        return {TICKER: FULL_WEIGHT if want_invested else 0.0}
