"""Crash-day low-volatility minus high-volatility spread.

Paper: Fauzi, R. and Wahyudi, I. (2016), "The effect of firm and stock
characteristics on stock returns: Stock market crash analysis", The Journal of
Finance and Data Science. doi:10.1016/j.jfds.2016.07.001

Rules (meta.json "rules"):
1. Universe: current S&P 500 members on each decision date (SPY is signal only,
   weight 0).
2. Each session, compute SPY's one-day close-to-close return. A crash day is a
   day with return <= -3%.
3. On a crash day with no open position, rank all members that have 60 sessions
   of history by the standard deviation of their last 60 daily returns.
4. Go long the lowest-volatility quintile with equal weights summing to +0.5,
   and short the highest-volatility quintile with equal weights summing to -0.5
   (gross exposure 1.0).
5. Hold the positions for 10 sessions from entry, with no rebalancing in
   between. Then set all weights to 0.
6. A new crash day during the holding period does not reset the clock. After
   the exit, a new entry needs a new crash day.
7. Between trades the portfolio is fully in cash. Expect it to be flat most of
   the time, because crash days are rare.

Implementation notes
* No state is kept on the strategy: the open position and its age come from
  ctx.holdings and ctx.sessions_held (sessions since the entry fill).
* While a position is open, return None (no trade, positions drift) until
  sessions_held reaches 10, then return {} (all weights 0). The exit order
  fills at the next session's close, per the engine's execution lag.
* "60 sessions of history" = 61 consecutive non-NaN closes in the window, giving
  60 daily returns; volatility is the sample standard deviation (ddof=1).
  Stocks with any NaN in that window are skipped.
* Quintile size = floor(n / 5) stocks per side (at least 1), where n is the
  number of rankable members. Ties in volatility are broken by ticker.
* SPY is excluded from the ranking and never given a weight.
* If the engine sells every held stock (e.g. all leave the index) before the
  10 sessions are up, the portfolio is flat and a new crash day may enter again.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
CRASH_RETURN = -0.03
VOL_WINDOW = 60
HOLD_SESSIONS = 10
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "D"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = [t for t, w in ctx.holdings.items() if t != SIGNAL and w != 0.0]
        if held:
            held_for = max(ctx.sessions_held(t, prices) for t in held)
            return {} if held_for >= HOLD_SESSIONS else None

        if SIGNAL not in prices.columns or len(prices) < VOL_WINDOW + 1:
            return None
        spy = prices[SIGNAL]
        prev, last = float(spy.iloc[-2]), float(spy.iloc[-1])
        if not (math.isfinite(prev) and math.isfinite(last)) or prev <= 0.0:
            return None
        if last / prev - 1.0 > CRASH_RETURN:
            return None

        window = prices.iloc[-(VOL_WINDOW + 1):].drop(columns=[SIGNAL])
        complete = window.columns[window.notna().all()]
        rets = window[complete].pct_change().iloc[1:]
        vol = rets.std()
        vol = vol[vol.map(lambda v: math.isfinite(float(v)))]
        n = len(vol)
        if n < 2:
            return None

        ranked = (
            pd.DataFrame({"vol": vol.to_numpy(), "ticker": vol.index.astype(str)})
            .sort_values(["vol", "ticker"], kind="mergesort")["ticker"]
            .tolist()
        )
        k = max(n // 5, 1)
        if 2 * k > n:
            return None
        longs, shorts = ranked[:k], ranked[-k:]

        out: dict[str, float] = {t: SIDE_GROSS / k for t in longs}
        out.update({t: -SIDE_GROSS / k for t in shorts})
        return out
