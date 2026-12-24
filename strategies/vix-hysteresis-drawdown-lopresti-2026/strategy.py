"""VIX hysteresis rule for equity drawdown management.

Paper: Lo Presti, F. (2026), "Does Implied Volatility Add Value for Equity
Drawdown Management? Evidence from a VIX Hysteresis Rule", SSRN working paper.
doi:10.2139/ssrn.7816538

Rules (meta.json "rules"):
1. Daily rebalance. The state is either EQUITY (100% SPY) or SAFE (100% BIL).
   The weight on ^VIX is always 0.
2. Replay the state through all available history in the window, in order,
   starting in SAFE. On each day, if the state is SAFE and the VIX close is
   below 14, the state becomes EQUITY. If the state is EQUITY and the VIX close
   is above 24, the state becomes SAFE. Otherwise the state is unchanged.
3. The target weights for the current decision date follow the state after
   processing that date's VIX close. The engine's next-session execution
   provides the one-day lag.
4. EQUITY: SPY weight 1.0, BIL weight 0. SAFE: BIL weight 1.0, SPY weight 0.
5. The rule is expected to be in SAFE (or waiting for the VIX to fall below 14)
   a substantial share of the time, roughly 30-40% of days. (Descriptive only;
   nothing to implement.)

Implementation notes
* The state is rebuilt from scratch on every call by looping over the VIX
  closes in the window (lookback = 504 sessions, about two years), starting in
  SAFE. Days where the VIX close is NaN are skipped. The state forgets the
  starting assumption as soon as the VIX closes below 14 (it can only be
  EQUITY afterwards until a close above 24), so a two-year window gives the
  same state as a longer replay unless the VIX stayed between 14 and 24 and
  never dipped below 14 for the whole window.
* Strict inequalities: below 14 means < 14.0, above 24 means > 24.0.
* When the portfolio already holds exactly the target (only the state's ETF),
  the strategy returns None ("no change") instead of re-sending the same
  weights, so a fully invested position is not traded daily for tiny drift.
  Any other holdings trigger the full target (1.0 on one ETF, 0 on the other,
  0 on ^VIX), so weights always sum to 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
EQUITY_TICKER = "SPY"
SAFE_TICKER = "BIL"
ENTER_BELOW = 14.0   # SAFE -> EQUITY when VIX close < 14
EXIT_ABOVE = 24.0    # EQUITY -> SAFE when VIX close > 24


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL", "^VIX"]
    rebalance = "D"
    lookback = 504

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        vix = prices[VIX].dropna()
        in_equity = False  # start in SAFE
        for level in vix.to_numpy(dtype=float):
            if not in_equity and level < ENTER_BELOW:
                in_equity = True
            elif in_equity and level > EXIT_ABOVE:
                in_equity = False

        target = EQUITY_TICKER if in_equity else SAFE_TICKER
        other = SAFE_TICKER if in_equity else EQUITY_TICKER

        held = {t for t, w in ctx.holdings.items() if w != 0.0}
        if held == {target}:
            return None

        return {target: 1.0, other: 0.0, VIX: 0.0}
