"""Anti-disposition FX trend with loss-cutting stops.

Paper: Heimer, R. Z. and Imas, A. (2021), "Biased by Choice: How Financial
Constraints Can Reduce Financial Mistakes", Review of Financial Studies.
doi:10.1093/rfs/hhab073
(The paper describes no trading rule. This is the library's own
anti-disposition proxy: see meta.json "replication".)

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, USD_JPY, USD_CHF, USD_CAD. Decide daily
   at each close.
2. Signal: sign of the pair's 60-weekday return (close today divided by close
   60 sessions ago, minus 1). Positive = long, negative = short.
3. Entry: if a pair is flat and its signal is non-zero and it is not blocked
   (see stop-loss), open a position of +/-0.25 NAV in the signal direction.
   Maximum gross exposure is 1.5.
4. Hold: keep an open position unchanged (no change) while the signal sign is
   unchanged and the stop has not been hit.
5. Stop-loss (cut losers): if the position's return since its entry price is
   -2% or worse at the close (in the direction of the position), set the weight
   to 0 and block re-entry in that pair until its 60-day signal sign flips.
6. Signal flip (no profit target, so winners run): if the signal sign flips
   against an open position, close it, and open the opposite position the same
   day unless blocked.
7. Positions are evaluated and traded per pair independently. Uninvested weight
   stays as unused capital.

Implementation notes
* The current position comes from ctx.holdings and the stop uses
  ctx.entry_price. The stop is close-based (checked on daily ECB closes only).
* No state is kept between calls, so the "blocked" flag is derived. While a pair
  is not blocked and its signal is non-zero, the rules keep it in a position.
  Once the first decision has been made, a flat pair with a non-zero signal is
  therefore a pair that was stopped out during the current signal run. Its block
  clears on the first session whose signal sign differs from the previous
  session's sign, and the pair is entered that day. So a flat pair is entered
  only when its signal sign changed today.
* At the first decision, the portfolio is empty and every pair with a non-zero
  signal is opened, as the extraction notes ask. "Empty portfolio" is used to
  detect this. One consequence is an approximation: if all six pairs were
  stopped out at the same time, they would be re-entered at once.
* If the signal flips against a position on the same close that its stop is
  hit, the flip rule applies: the position is reversed. The loss is cut either
  way, and the stop's block would clear on the flip itself.
* A zero signal (exactly unchanged price) is neither a flip nor an entry
  signal: an open position is held and a flat pair stays flat. A missing or
  invalid price is treated as a zero signal.
* All six pairs at 0.25 NAV give a gross exposure of 1.5.
* lookback = 70 weekdays: 62 rows give today's and yesterday's 60-day returns.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_DAYS = 60
POSITION = 0.25
STOP_LOSS = -0.02


def _sign(now: float, then: float) -> int:
    """Sign of now / then - 1; 0 if either price is missing or invalid."""
    if not (math.isfinite(now) and math.isfinite(then)) or then <= 0.0:
        return 0
    r = now / then - 1.0
    return 1 if r > 0.0 else (-1 if r < 0.0 else 0)


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "USD_JPY", "USD_CHF", "USD_CAD"]
    rebalance = "D"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if len(prices) < SIGNAL_DAYS + 2:
            return None
        first_decision = not any(abs(w) > 0.0 for w in ctx.holdings.values())
        out: dict[str, float | None] = {}
        for t in self.universe:
            p = prices[t].to_numpy(dtype=float)
            sig = _sign(p[-1], p[-1 - SIGNAL_DAYS])
            prev = _sign(p[-2], p[-2 - SIGNAL_DAYS])
            held = float(ctx.holdings.get(t, 0.0))

            if held != 0.0:
                d = 1 if held > 0.0 else -1
                if sig == -d:
                    # Signal flip: close and open the opposite position.
                    out[t] = float(POSITION * sig)
                    continue
                entry = ctx.entry_price.get(t)
                if entry is not None and entry > 0.0 and math.isfinite(p[-1]):
                    ret = d * (p[-1] / entry - 1.0)
                    if ret <= STOP_LOSS:
                        out[t] = 0.0  # stop-loss: cut the loser
                        continue
                out[t] = None  # hold unchanged
            else:
                if sig != 0 and (first_decision or sig != prev):
                    out[t] = float(POSITION * sig)  # entry
                else:
                    out[t] = None  # stay flat (blocked or no signal)

        if all(v is None for v in out.values()):
            return None
        return out
