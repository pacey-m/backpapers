"""Short-hold weekly moving-average breakouts in 3X leveraged ETFs.

Paper: 韩英善 (2026), "FHAT Technical Note 066: Impulse Duration and Post-Peak
Drawdowns After Weekly Moving-Average Breakouts in 3X ETFs", Zenodo.
doi:10.5281/zenodo.24036762

Rules (meta.json "rules"):
1. Universe: SOXL, SOXS, TQQQ, SQQQ, UPRO, SPXU. The strategy is called every
   session (D).
2. Weekly series: for each ETF, take the adjusted close of the last session of
   each calendar week. The current week counts only when today is the last
   session of the week (the next session falls in a new ISO week).
3. Breakout signal, checked only on the last session of each week: the ETF has
   a breakout if this week's close is strictly above its 20-week simple moving
   average (the current weekly close and the 19 before it), and the previous
   week's close was at or below the 20-week SMA computed one week earlier.
4. Entry: each ETF with a breakout that is not already held is bought; the order
   fills at the next session's close, which becomes its entry date.
5. Exit by time: sell a position on the decision date that is 3 sessions after
   its entry date (it fills one session later, so about 4 trading days are held).
6. Exit by stop: also sell a position early if today's close is at least 20%
   below the highest close since its entry date.
7. A new breakout on an ETF that is already held does not extend its holding
   period.
8. Sizing: with n open positions (after today's entries and exits), each gets
   weight 1/3 of NAV when n <= 3, otherwise 1/n each. The total is therefore at
   most 100% of NAV and long only. The rest is held in cash, which earns nothing.
9. On sessions with no entry and no exit, return 'no change' so weights drift.
   On sessions with a change, reset all open positions to the sizing rule.

Implementation notes
* The last session of the week is ctx.is_week_end (the engine knows the NYSE
  calendar). Signals are only computed on those sessions, so the latest weekly
  row is always a complete week. Weeks are Monday-Sunday periods ("W"), which
  match ISO weeks.
* "Already held" means present in ctx.holdings at the decision. An ETF that is
  held and exits today is not re-bought on a breakout the same day (simplest
  reading of rules 4 and 7).
* Time exit: sessions_held >= 3 (normally exactly 3). The stop is close-based:
  peak = highest close from the entry date to today inclusive.
* lookback = 160 sessions (~32 weeks) gives at least the 21 weekly closes the
  two SMAs need; with fewer, no breakout is signalled.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WEEKS = 20
HOLD_SESSIONS = 3
STOP_DRAWDOWN = 0.20
MIN_SLOTS = 3


class Strategy(BaseStrategy):
    universe = ["SOXL", "SOXS", "TQQQ", "SQQQ", "UPRO", "SPXU"]
    rebalance = "D"
    lookback = 160

    def _breakouts(self, prices: pd.DataFrame) -> set[str]:
        weekly = prices.groupby(prices.index.to_period("W")).last()
        if len(weekly) < SMA_WEEKS + 1:
            return set()
        sma = weekly.rolling(SMA_WEEKS).mean()
        out = set()
        for t in self.universe:
            cur, cur_sma = weekly[t].iloc[-1], sma[t].iloc[-1]
            prev, prev_sma = weekly[t].iloc[-2], sma[t].iloc[-2]
            if pd.isna(cur) or pd.isna(cur_sma) or pd.isna(prev) or pd.isna(prev_sma):
                continue
            if cur > cur_sma and prev <= prev_sma:
                out.add(t)
        return out

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = [t for t in self.universe if ctx.holdings.get(t, 0.0) != 0.0]

        exits = set()
        for t in held:
            if ctx.sessions_held(t, prices) >= HOLD_SESSIONS:
                exits.add(t)
                continue
            entered = ctx.entry_date.get(t)
            since = prices.loc[prices.index >= entered, t] if entered is not None else prices[t].iloc[-1:]
            peak = float(since.max())
            close = float(prices[t].iloc[-1])
            if peak > 0.0 and close <= (1.0 - STOP_DRAWDOWN) * peak:
                exits.add(t)

        entries = set()
        if ctx.is_week_end:
            entries = {t for t in self._breakouts(prices) if t not in held}

        if not exits and not entries:
            return None

        open_pos = [t for t in self.universe if (t in held and t not in exits) or t in entries]
        n = len(open_pos)
        w = 1.0 / max(n, MIN_SLOTS) if n > 0 else 0.0
        return {t: (float(w) if t in open_pos else 0.0) for t in self.universe}
