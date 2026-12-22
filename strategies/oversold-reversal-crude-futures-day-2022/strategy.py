"""Oversold Stochastic/RSI reversal on WTI and Brent futures.

Paper: Day, M.-Y., Ni, Y., Hsu, C. and Huang, P. (2022), "Do Investment
Strategies Matter for Trading Global Clean Energy and Global Energy ETFs?",
Energies 15(9), 3328. doi:10.3390/en15093328

Rules (meta.json "rules"):
1. Instruments: CL=F and BZ=F, evaluated independently each session on
   back-adjusted daily closes.
2. Stochastic K per instrument: using closes only,
   RSV = 100*(close - min close of last 9 sessions)/(max close of last 9
   sessions - min close of last 9 sessions), and 50 if the range is zero.
   Initialise K = 50 and D = 50 at the start of history. Then
   K = (2/3)*K_prev + (1/3)*RSV and D = (2/3)*D_prev + (1/3)*K. Warm up the
   recursion over all available history in the window.
3. RSI14 per instrument: Wilder smoothing. The first average gain and loss are
   the simple averages over the first 14 daily close-to-close changes.
   Afterwards AG = (13*AG_prev + gain)/14 and AL = (13*AL_prev + loss)/14.
   RSI = 100 - 100/(1+AG/AL), and RSI = 100 if AL = 0.
4. Entry: on each session, if an instrument is flat and (K <= 20 or RSI <= 30),
   open a long position in it. Execution is at the next session's close.
5. Exit: close the position once it has been held 100 sessions since entry.
   Do not add to or reset an open position when a new signal appears during
   the hold. A new signal after the exit can re-enter.
6. Sizing: each open position has weight 0.5 of NAV. If only one is open, its
   weight stays 0.5 and the rest is cash. Never short. Gross exposure <= 1.0.
7. On days with no entry or exit, return no change.

Implementation notes
* The K/D and RSI recursions are recomputed on every call over the whole
  window passed in (lookback = 300 sessions), so the result is deterministic.
  The first RSV is the first session with 9 closes in the window; K starts at
  50 before it. D is computed per the rules but not used by the signal.
* Holding period: ctx.sessions_held counts sessions since the entry session
  (the session the buy executed). The exit decision is made once it reaches
  100; the sell then executes at the next session's close (engine lag).
* Held positions are kept with None (they drift with price, no rebalancing);
  flat instruments without a signal are kept flat with None. If nothing
  changes for either instrument, the method returns None.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STOCH_WINDOW = 9
RSI_WINDOW = 14
K_ENTRY = 20.0
RSI_ENTRY = 30.0
HOLD_SESSIONS = 100
POSITION_WEIGHT = 0.5


def _stoch_k(close: pd.Series) -> float:
    lo = close.rolling(STOCH_WINDOW).min()
    hi = close.rolling(STOCH_WINDOW).max()
    k = 50.0
    d = 50.0
    for c, l, h in zip(close.to_numpy(), lo.to_numpy(), hi.to_numpy()):
        if np.isnan(l) or np.isnan(h):
            continue
        rng = h - l
        rsv = 50.0 if rng == 0.0 else 100.0 * (c - l) / rng
        k = (2.0 / 3.0) * k + (1.0 / 3.0) * rsv
        d = (2.0 / 3.0) * d + (1.0 / 3.0) * k
    return float(k)


def _rsi(close: pd.Series) -> float:
    diff = close.diff().dropna().to_numpy()
    if len(diff) < RSI_WINDOW:
        return float("nan")
    gains = np.clip(diff, 0.0, None)
    losses = np.clip(-diff, 0.0, None)
    ag = float(gains[:RSI_WINDOW].mean())
    al = float(losses[:RSI_WINDOW].mean())
    for g, l in zip(gains[RSI_WINDOW:], losses[RSI_WINDOW:]):
        ag = (13.0 * ag + g) / 14.0
        al = (13.0 * al + l) / 14.0
    if al == 0.0:
        return 100.0
    return float(100.0 - 100.0 / (1.0 + ag / al))


class Strategy(BaseStrategy):
    universe = ["CL=F", "BZ=F"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0) != 0.0
            if held:
                if ctx.sessions_held(t, prices) >= HOLD_SESSIONS:
                    out[t] = 0.0
                    changed = True
                else:
                    out[t] = None
                continue
            close = prices[t].dropna()
            if len(close) < max(STOCH_WINDOW, RSI_WINDOW + 1):
                out[t] = None
                continue
            k = _stoch_k(close)
            rsi = _rsi(close)
            signal = k <= K_ENTRY or (not np.isnan(rsi) and rsi <= RSI_ENTRY)
            if signal:
                out[t] = POSITION_WEIGHT
                changed = True
            else:
                out[t] = None
        return out if changed else None
