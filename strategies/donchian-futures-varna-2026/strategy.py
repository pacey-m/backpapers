"""Long-short 20/10 Donchian breakout on diversified futures.

Paper: Varna, R. (2026), "The Sharpe That Forgot the Cash: Claimed versus
Replicated Performance across 252 Systematic Strategies", Zenodo.
doi:10.5281/zenodo.25781296
The paper tests the 20/10 breakout on Bitcoin only. The futures markets and the
short side are our extension.

Rules (meta.json "rules"):
1. Each day, for each of nine futures separately (the choice of markets is ours;
   the source uses Bitcoin), compare today's close of the back-adjusted
   front-contract series with the highest and lowest closes of the preceding 20
   sessions and of the preceding 10 sessions, today excluded (our choice of
   closes and windows around the source's 20/10 lengths).
2. Long side: a market that is not long becomes long when today's close is
   strictly above the highest close of the previous 20 sessions. A long position
   is closed when the close is strictly below the lowest close of the previous
   10 sessions (our choice of definition for the source's 20/10 channel).
3. Short side, the mirror image (our choice, not in the source): a market that
   is not short becomes short when today's close is strictly below the lowest
   close of the previous 20 sessions. A short position is closed when the close
   is strictly above the highest close of the previous 10 sessions.
4. A market with no open trade stays flat until a new 20-session breakout. If
   the close that ends a trade is also a 20-session breakout the other way, the
   position reverses on that same day. Otherwise it keeps its current state
   (our choice).
5. Each market has a fixed slot of one ninth of NAV in notional terms: weight
   +1/9 when long, -1/9 when short and 0 when flat, so gross exposure is at most
   100%. There is no volatility scaling, stop-loss or other filter (our choice).
6. New target weights are sent only on days when at least one market changes
   between long, short and flat, and all nine are then reset to their slot
   weights. On other days nothing is traded (our choice).

Implementation notes
* Each market's state (+1, 0, -1) is rebuilt on every call by replaying the
  rules from flat over the window, starting at the first close with 20 prior
  closes. No state is stored. Any 20-session breakout fixes the state whatever
  it was before, so the replay does not depend on where the window starts once
  the window holds one breakout.
* "Sessions" are each market's own non-missing closes. If today's close is
  missing, the market keeps its previous state. A market with fewer than 21
  closes is flat.
* Each session the 10-session exit is applied first, then the 20-session entry
  if the market is flat, which gives same-day reversal.
* A change of state is detected by comparing the sign of each current position
  (ctx.holdings) with its target state. This also covers the first decision.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_WINDOW = 20
EXIT_WINDOW = 10
SLOT = 1.0 / 9.0


def _state(closes: list[float]) -> int:
    """Replay the breakout rules from flat: +1 long, -1 short, 0 flat."""
    state = 0
    for i in range(ENTRY_WINDOW, len(closes)):
        close = closes[i]
        exit_window = closes[i - EXIT_WINDOW:i]
        if state == 1 and close < min(exit_window):
            state = 0
        elif state == -1 and close > max(exit_window):
            state = 0
        if state == 0:
            entry_window = closes[i - ENTRY_WINDOW:i]
            if close > max(entry_window):
                state = 1
            elif close < min(entry_window):
                state = -1
    return state


class Strategy(BaseStrategy):
    universe = ["CL=F", "NG=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "ZN=F", "6E=F", "6J=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = {t: _state(prices[t].dropna().tolist()) for t in self.universe}

        changed = False
        for ticker, state in target.items():
            held = ctx.holdings.get(ticker, 0.0)
            held_sign = int(held > 0.0) - int(held < 0.0)
            if held_sign != state:
                changed = True

        if not changed:
            return None
        return {t: SLOT * state for t, state in target.items()}
