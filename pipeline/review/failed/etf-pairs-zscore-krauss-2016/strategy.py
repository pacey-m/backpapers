"""ETF pairs trading on rolling-hedge-ratio spread z-scores.

Paper: Krauss, C. (2016), "Statistical Arbitrage Pairs Trading Strategies:
Review and Outlook", Journal of Economic Surveys. doi:10.1111/joes.12153

Rules (meta.json "rules"):
1. Pairs (Y, X): (GLD, SLV), (EWA, EWC), (EWG, EWQ), (XLE, XOP), (KBE, KRE),
   (LQD, HYG). Each pair is handled independently, once per session.
2. On each session close, for each pair, regress log(Y) on log(X) by OLS over
   the last 250 sessions to get slope b. Spread s_t = log(Y_t) - b*log(X_t).
3. Compute the z-score of the latest spread against the mean and standard
   deviation of the spread over the last 60 sessions (spread series computed
   with the current b).
4. Flat pair: if z > 2 open a short-spread position (short Y, long X); if
   z < -2 open a long-spread position (long Y, short X).
5. Open pair: close it when |z| < 0.5 (mean reversion), when |z| > 4
   (stop-loss), or after 40 sessions held. Otherwise keep the position
   unchanged (no change on days without a signal).
6. Sizing: each open pair has gross exposure 0.30 of NAV. With |b| the hedge
   ratio, the Y leg weight is +/-0.30/(1+|b|) and the X leg weight is the
   opposite sign times |b| times that amount, so gross is 0.30. Maximum gross
   with six pairs open is 1.8. If a ticker appears in no open pair its weight
   is 0; capital not in positions stays in cash.
7. Hedge ratio is fixed at entry for the life of the trade (leg weights are set
   at entry and held unchanged until exit).
8. Orders execute at the next session's close at the engine's default cost.

Implementation notes
* No state is kept: a pair is "open" when either of its legs appears in
  ctx.holdings. Open pairs that do not exit get None for both legs, so they are
  not traded (the entry hedge ratio and leg weights stay as set at entry and
  drift with prices, as the engine does for any kept position).
* If no pair enters or exits on a session, the method returns None.
* The OLS slope is cov(logY, logX) / var(logX) over exactly 250 sessions; a
  pair with fewer than 250 jointly priced sessions (or zero variance) gives no
  z-score: it cannot be entered, and an open pair can then only hit the time stop.
* The 60-session standard deviation is the sample standard deviation (ddof=1).
* Time stop: exit when ctx.sessions_held(leg) >= 40 (sessions since the entry
  execution session). The leg used is Y, or X if only X is held.
* The X leg's sign is always opposite to Y's, as rule 6 states, even if b < 0.
* Signals are checked on daily closes only, so the |z| > 4 stop is close-based.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    ("GLD", "SLV"),
    ("EWA", "EWC"),
    ("EWG", "EWQ"),
    ("XLE", "XOP"),
    ("KBE", "KRE"),
    ("LQD", "HYG"),
]
HEDGE_WINDOW = 250
Z_WINDOW = 60
ENTRY_Z = 2.0
EXIT_Z = 0.5
STOP_Z = 4.0
MAX_HOLD = 40
PAIR_GROSS = 0.30


def _zscore(prices: pd.DataFrame, y: str, x: str) -> tuple[float, float] | None:
    """Return (z, b) for the pair, or None when it cannot be computed."""
    pair = prices[[y, x]].iloc[-HEDGE_WINDOW:].dropna()
    if len(pair) < HEDGE_WINDOW or (pair <= 0).to_numpy().any():
        return None
    ly = np.log(pair[y].to_numpy(dtype=float))
    lx = np.log(pair[x].to_numpy(dtype=float))
    dx = lx - lx.mean()
    var_x = float((dx * dx).sum())
    if var_x <= 0.0 or not math.isfinite(var_x):
        return None
    b = float((dx * (ly - ly.mean())).sum()) / var_x
    spread = (ly - b * lx)[-Z_WINDOW:]
    std = float(np.std(spread, ddof=1))
    if not math.isfinite(std) or std <= 0.0:
        return None
    z = (float(spread[-1]) - float(spread.mean())) / std
    if not math.isfinite(z) or not math.isfinite(b):
        return None
    return z, b


class Strategy(BaseStrategy):
    universe = ["GLD", "SLV", "EWA", "EWC", "EWG", "EWQ",
                "XLE", "XOP", "KBE", "KRE", "LQD", "HYG"]
    rebalance = "D"
    lookback = HEDGE_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for y, x in PAIRS:
            signal = _zscore(prices, y, x)
            hy = float(ctx.holdings.get(y, 0.0))
            hx = float(ctx.holdings.get(x, 0.0))
            if hy != 0.0 or hx != 0.0:
                anchor = y if hy != 0.0 else x
                held = ctx.sessions_held(anchor, prices)
                exit_now = held >= MAX_HOLD
                if signal is not None:
                    z = signal[0]
                    exit_now = exit_now or abs(z) < EXIT_Z or abs(z) > STOP_Z
                if exit_now:
                    out[y], out[x] = 0.0, 0.0
                    changed = True
                else:
                    out[y], out[x] = None, None
            elif signal is not None and abs(signal[0]) > ENTRY_Z:
                z, b = signal
                sign = -1.0 if z > 0 else 1.0
                leg = PAIR_GROSS / (1.0 + abs(b))
                out[y] = float(sign * leg)
                out[x] = float(-sign * abs(b) * leg)
                changed = True
            else:
                out[y], out[x] = 0.0, 0.0
        return out if changed else None
