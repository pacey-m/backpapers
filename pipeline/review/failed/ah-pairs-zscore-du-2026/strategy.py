"""A-H dual-listed pairs trading (z-score spread reversion).

Paper: Du, K., Zhou, Z. Z., Kang, S. and Li, J. (2026), "Stock connect and the
decline of cross-market arbitrage: evidence from A-H pairs trading", Applied
Economics Letters. doi:10.1080/13504851.2026.2770799

Rules (meta.json "rules"):
1. Universe: ten pairs, each made of the A-share and H-share of the same
   company: (601398.SS, 1398.HK), (601939.SS, 0939.HK), (601988.SS, 3988.HK),
   (601318.SS, 2318.HK), (600036.SS, 3968.HK), (601628.SS, 2628.HK),
   (601857.SS, 0857.HK), (600028.SS, 0386.HK), (601088.SS, 1088.HK),
   (600585.SS, 0914.HK).
2. Prices are the adjusted daily closes in local currency (CNY for the A-share,
   HKD for the H-share). They are forward-filled on the engine's session
   calendar when one market is closed. No currency conversion is applied.
3. Every session, for each pair compute the spread s_t = ln(P_A,t) - ln(P_H,t).
4. Over the last 120 sessions, ending today and including today, compute the
   mean m_t and the sample standard deviation sd_t of s. The z-score is
   z_t = (s_t - m_t) / sd_t. Skip a pair if it has fewer than 120 valid
   observations or if sd_t is 0.
5. Entry, for a pair with no open position: if z_t > 2.0 (the A-share is rich),
   open the pair short the A-share at weight -0.10 and long the H-share at
   weight +0.10. If z_t < -2.0 (the A-share is cheap), open it long the A-share
   at +0.10 and short the H-share at -0.10.
6. Exit, for an open pair: close both legs (weights 0) when z_t crosses zero,
   that is when it reaches 0 or beyond on the opposite side from entry. Also
   close them when |z_t| > 4.0 in the direction of the trade (stop-loss), or
   when the position has been open for 60 sessions (maximum trading period).
7. After an exit, the pair may re-enter on a later session if the entry
   condition holds again. A pair is not re-entered on the same session it exits.
8. Each pair uses a fixed 10% of NAV per leg, so total gross exposure is at most
   2.0 with all ten pairs open. Pairs with no position contribute zero weight,
   and that capital stays in cash. Weights are not re-sized while a pair is
   open; they stay at the target +-0.10.

Implementation notes
* Pair state comes from ctx.holdings: open with direction +1 (long A) if the
  A-share weight is positive, -1 (short A) if negative. If only the H leg is
  held, the direction is the opposite of its sign. Holding length is
  ctx.sessions_held on the A leg (or the H leg if A is not held).
* The z-score uses the last 120 valid (non-NaN) spread observations, ddof=1.
  A new entry also requires both legs to be priced on the decision date; an
  exit may use the z-score of the last valid spread.
* Exits: long-A exits when z >= 0 or z < -4; short-A exits when z <= 0 or
  z > 4; either exits after 60 sessions held. Stops are close-based.
* Open pairs with no exit are kept as they are (None, not re-sized); if no pair
  enters or exits, the method returns None (no trade).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    ("601398.SS", "1398.HK"),
    ("601939.SS", "0939.HK"),
    ("601988.SS", "3988.HK"),
    ("601318.SS", "2318.HK"),
    ("600036.SS", "3968.HK"),
    ("601628.SS", "2628.HK"),
    ("601857.SS", "0857.HK"),
    ("600028.SS", "0386.HK"),
    ("601088.SS", "1088.HK"),
    ("600585.SS", "0914.HK"),
]
WINDOW = 120
ENTRY_Z = 2.0
STOP_Z = 4.0
MAX_HOLD = 60
LEG_WEIGHT = 0.10


class Strategy(BaseStrategy):
    universe = [t for pair in PAIRS for t in pair]
    rebalance = "D"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for a, h in PAIRS:
            wa = float(ctx.holdings.get(a, 0.0))
            wh = float(ctx.holdings.get(h, 0.0))
            if wa != 0.0:
                direction, held = (1 if wa > 0 else -1), ctx.sessions_held(a, prices)
            elif wh != 0.0:
                direction, held = (-1 if wh > 0 else 1), ctx.sessions_held(h, prices)
            else:
                direction, held = 0, 0

            z = self._zscore(prices[a], prices[h])
            if z is None:
                valid_today = False
            else:
                zval, valid_today = z

            if direction != 0:
                exit_now = held >= MAX_HOLD
                if z is not None:
                    if direction == 1 and (zval >= 0.0 or zval < -STOP_Z):
                        exit_now = True
                    if direction == -1 and (zval <= 0.0 or zval > STOP_Z):
                        exit_now = True
                if exit_now:
                    out[a], out[h] = 0.0, 0.0
                    changed = True
                else:
                    out[a], out[h] = None, None
                continue

            if z is not None and valid_today:
                if zval > ENTRY_Z:
                    out[a], out[h] = -LEG_WEIGHT, LEG_WEIGHT
                    changed = True
                    continue
                if zval < -ENTRY_Z:
                    out[a], out[h] = LEG_WEIGHT, -LEG_WEIGHT
                    changed = True
                    continue
            out[a], out[h] = None, None

        return out if changed else None

    @staticmethod
    def _zscore(pa: pd.Series, ph: pd.Series) -> tuple[float, bool] | None:
        """(z of the last valid spread, whether it is today's) or None to skip."""
        ok = (pa > 0) & (ph > 0)
        spread = (np.log(pa.where(ok)) - np.log(ph.where(ok))).dropna()
        if len(spread) < WINDOW:
            return None
        window = spread.iloc[-WINDOW:]
        sd = float(window.std(ddof=1))
        if not np.isfinite(sd) or sd <= 0.0:
            return None
        z = (float(window.iloc[-1]) - float(window.mean())) / sd
        if not np.isfinite(z):
            return None
        return z, bool(window.index[-1] == pa.index[-1])
