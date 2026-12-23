"""Fading positive news-jump overreaction (Metaverse disclosure proxy).

Paper: Aharon, D. Y., Demir, E. and Siev, S. (2022), "Real returns from unreal
world? Market reaction to Metaverse disclosures", Research in International
Business and Finance. doi:10.1016/j.ribaf.2022.101778

Rules (meta.json "rules"):
1. Each session, for every current S&P 500 member, compute the 3-session
   cumulative return minus SPY's 3-session cumulative return (abnormal jump).
2. An event triggers when the abnormal jump is at least +10% and the stock is
   not already held short. If more than 25 shorts would be open, keep only
   those with the largest jumps and ignore the rest.
3. On a trigger, open a short of -2% of NAV in that stock (the order fills at
   the next session close under the engine's rules).
4. Hold each short for 21 sessions after entry, then close it. No stop-loss.
   Close early if the stock leaves the index or its data ends.
5. Hold a long SPY position equal in size to the total absolute short
   exposure, so the book is roughly market-neutral. Maximum short exposure is
   50% of NAV, so gross exposure is at most 1.0.
6. With no open shorts, hold only cash (0 weight in everything). The strategy
   is flat in SPY too, so it is out of the market whenever there are no events.

Implementation notes
* The 3-session return uses the last 4 closes (t-3 to t). Stocks with any NaN
  in those 4 closes are skipped; if SPY's window is incomplete, no new events.
* A short is closed at the first decision where ``ctx.sessions_held`` (sessions
  since the entry fill) reaches 21; the closing order fills one session later,
  as all orders do.
* Open shorts that stay are returned as ``None`` (kept, not rebalanced; they
  drift with price). A held short whose latest close is NaN (data ended) is set
  to 0. A stock that left the index is not in ``prices`` and is sold by the
  engine; it is not counted in the hedge.
* The 25-short cap counts shorts still open after today's exits; candidates
  are ranked by abnormal jump (largest first), ties broken by ticker. 25 x 2%
  gives the 50% maximum short exposure.
* SPY is set every session to the sum of the absolute weights of the shorts
  kept (their current drifted weights) plus 2% per new short, as the rules ask
  for a hedge equal to the total short exposure. With no shorts it is 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
WINDOW = 3            # sessions in the abnormal-jump window
THRESHOLD = 0.10      # minimum abnormal jump to trigger
SHORT_SIZE = 0.02     # NAV fraction per short
MAX_SHORTS = 25       # 25 x 2% = 50% maximum short exposure
HOLD_SESSIONS = 21


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        cols = set(prices.columns)
        last = prices.iloc[-1]
        out: dict[str, float | None] = {}
        exposure = 0.0
        n_open = 0
        held_short: set[str] = set()

        # Existing shorts: exit after 21 sessions or when data ends, else keep.
        for t in sorted(ctx.holdings):
            w = float(ctx.holdings[t])
            if t == HEDGE or w >= 0.0:
                continue
            held_short.add(t)
            if t not in cols:
                continue  # left the index: the engine sells it
            px = last[t]
            if pd.isna(px) or not math.isfinite(float(px)) or \
                    ctx.sessions_held(t, prices) >= HOLD_SESSIONS:
                out[t] = 0.0
            else:
                out[t] = None
                exposure += abs(w)
                n_open += 1

        # New events.
        slots = MAX_SHORTS - n_open
        if slots > 0 and len(prices) > WINDOW and HEDGE in cols:
            window = prices.iloc[-(WINDOW + 1):]
            first = window.iloc[0]
            valid = window.notna().all() & (first > 0)
            if bool(valid[HEDGE]):
                ret = window.iloc[-1] / first - 1.0
                spy_ret = float(ret[HEDGE])
                stocks = [c for c in prices.columns
                          if c != HEDGE and bool(valid[c]) and c not in held_short]
                abn = (ret[stocks] - spy_ret).astype(float)
                cands = abn[abn >= THRESHOLD].sort_index()
                cands = cands.sort_values(ascending=False, kind="stable")
                for t in cands.index[:slots]:
                    out[str(t)] = -SHORT_SIZE
                    exposure += SHORT_SIZE

        out[HEDGE] = float(exposure)
        return out
