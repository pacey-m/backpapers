"""Supplier drift after customer earnings-day shocks.

Paper: Parmar, P. (2026), "Supply Chain Lead-Lag Alpha via SEC 10-K/10-Q
Textual Embeddings and Cross-asset Earnings Drift", SSRN working paper.
doi:10.2139/ssrn.7816078

Rules (meta.json "rules"):
1. Pairs (customer to supplier): AAPL to SWKS, AAPL to AVGO, AAPL to QCOM,
   GM to APTV.
2. Decide each session close. For each pair, compute the customer's
   close-to-close return r on that day and the standard deviation s of its
   daily returns over the previous 60 sessions (excluding today).
3. A shock occurs if |r| >= 4% and |r| >= 3*s. This is a proxy for an
   earnings-announcement reaction, since earnings dates are not available.
4. On a shock, open a position in the supplier: long if r > 0, short if r < 0.
   Each pair's weight is 0.25 of NAV. The trade executes at the next
   session's close.
5. Hold each position for 5 sessions counted from the entry date, then close
   it. If a new shock occurs in the same pair while a position is open,
   replace the position with the new signal's direction and restart the
   5-session clock.
6. Each supplier appears in only one pair, so there are no netting conflicts,
   and the maximum gross exposure is 1.0. Customers are signal-only
   (weight 0). Uninvested capital stays in cash at 0%.
7. Expect to hold no position in most sessions, since shocks are rare.

Implementation notes
* s is the sample standard deviation (ddof=1) of the 60 daily returns before
  today. A pair whose customer lacks 61 returns (or whose supplier has no
  price today) cannot signal; it is skipped.
* Holding period: a shock decided at close d enters at close d+1 (the entry
  date). The exit is decided at close d+5 and executes at close d+6, so the
  position is held for exactly 5 sessions after the entry date.
* The 5-session clock is counted from the pair's most recent shock found in
  the price window, not from ctx.entry_date. The engine keeps the entry date
  when the same-direction weight is re-sent, so ctx.entry_date would not
  restart the clock that rule 5 requires. If a supplier is held but no shock
  appears in the window, ctx.sessions_held is used instead (exit at 4, which
  is the same timing).
* On a shock day the supplier gets its full 0.25 weight in the shock's
  direction, even if it already holds a position. That re-sizes any drifted
  position back to 0.25.
* A held position that is not due to close is kept untouched (None). If
  nothing changes in any pair, the method returns None and nothing trades.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [("AAPL", "SWKS"), ("AAPL", "AVGO"), ("AAPL", "QCOM"), ("GM", "APTV")]
VOL_WINDOW = 60
MIN_MOVE = 0.04
SIGMA_MULT = 3.0
PAIR_WEIGHT = 0.25
HOLD_SESSIONS = 5


class Strategy(BaseStrategy):
    universe = ["AAPL", "SWKS", "AVGO", "QCOM", "GM", "APTV"]
    rebalance = "D"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        n = len(prices)
        for customer, supplier in PAIRS:
            rets = prices[customer].pct_change(fill_method=None)
            sd = rets.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).std().shift(1)
            shock = ((rets.abs() >= MIN_MOVE) & (rets.abs() >= SIGMA_MULT * sd)).fillna(False)
            shock_pos = [i for i, flag in enumerate(shock.to_numpy()) if bool(flag)]

            supplier_priced = pd.notna(prices[supplier].iloc[-1])
            held = ctx.holdings.get(supplier, 0.0) != 0.0

            if shock_pos and shock_pos[-1] == n - 1 and supplier_priced:
                r = float(rets.iloc[-1])
                out[supplier] = PAIR_WEIGHT if r > 0 else -PAIR_WEIGHT
                changed = True
                continue

            if held:
                if shock_pos:
                    sessions_since_signal = n - 1 - shock_pos[-1]
                    due = sessions_since_signal >= HOLD_SESSIONS
                else:
                    due = ctx.sessions_held(supplier, prices) >= HOLD_SESSIONS - 1
                if due:
                    out[supplier] = 0.0
                    changed = True
                else:
                    out[supplier] = None
            else:
                out[supplier] = 0.0

        if not changed:
            return None
        for customer in ("AAPL", "GM"):
            out[customer] = 0.0
        return out
