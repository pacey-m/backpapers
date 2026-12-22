"""Momentum in clean energy ETF, contrarian oversold buying in energy ETF.

Paper: Day, M.-Y., Ni, Y., Hsu, C. and Huang, P. (2022), "Do Investment
Strategies Matter for Trading Global Clean Energy and Global Energy ETFs?",
Energies 15(9), 3328. doi:10.3390/en15093328

Rules (meta.json "rules"):
1. Two independent sleeves, each sized at 50% of NAV when in a position; the
   rest is cash.
2. Sleeve A (ICLN, momentum): compute SMA20 and SMA60 of daily closes. Also
   compute the 9-session stochastic: RSV = 100*(close - min close over last 9
   sessions)/(max close - min close over last 9 sessions), with RSV = 50 if the
   range is zero. K = 2/3*K_prev + 1/3*RSV and D = 2/3*D_prev + 1/3*K, both
   initialised at 50.
3. Sleeve A entry: when flat in ICLN, on a day where SMA20 crosses above SMA60
   (SMA20>SMA60 today and <= yesterday) or K crosses above D (K>D today and
   K<=D yesterday), go long ICLN at 0.5 NAV. The order fills at the next
   session close per the engine.
4. Sleeve B (IXC, contrarian): compute the same K, and RSI14 with Wilder
   smoothing (initial average gain/loss = simple 14-day average, then
   avg = (prev*13 + current)/14).
5. Sleeve B entry: when flat in IXC, on a day where K <= 20 or RSI14 <= 30, go
   long IXC at 0.5 NAV.
6. Exit for both sleeves: close the position 100 sessions after entry (using
   the engine's recorded entry date). New signals while a position is open are
   ignored and do not extend the hold. After the exit, the sleeve may re-enter
   on the next fresh signal.
7. Never short.

Implementation notes
* Indicators use closes only. K and D are warmed up from the start of the
  window passed in (lookback = 300 sessions), starting at 50 on the first
  session with a full 9-session range; with a 1/3 smoothing factor the
  starting value is forgotten long before the last row, and a fixed window
  keeps the output deterministic. RSI14 is likewise seeded at the start of
  the window (simple average of the first 14 changes, then Wilder smoothing).
* "Flat" is read from ctx.holdings. The exit fires when
  ctx.sessions_held(ticker) >= 100, i.e. on the 100th session after the entry
  fill (the exit then fills one session later per the engine). On the exit
  decision day no new entry is taken for that sleeve (the position is still
  open); it may re-enter from the next day on.
* Sleeve B's entry is a level condition, so "fresh signal" is read simply as
  any day the condition holds while the sleeve is flat.
* A held sleeve that is not exiting is returned as None (kept, drifting with
  its price); if nothing happens in either sleeve the method returns None.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVE = 0.5
SMA_FAST = 20
SMA_SLOW = 60
STOCH_N = 9
RSI_N = 14
K_OVERSOLD = 20.0
RSI_OVERSOLD = 30.0
HOLD_SESSIONS = 100


def _stochastic_kd(close: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    lo = close.rolling(STOCH_N).min().to_numpy()
    hi = close.rolling(STOCH_N).max().to_numpy()
    c = close.to_numpy()
    k = np.full(len(c), np.nan)
    d = np.full(len(c), np.nan)
    k_prev, d_prev = 50.0, 50.0
    for i in range(len(c)):
        if np.isnan(lo[i]) or np.isnan(hi[i]):
            continue
        rng = hi[i] - lo[i]
        rsv = 50.0 if rng <= 0.0 else 100.0 * (c[i] - lo[i]) / rng
        k_prev = 2.0 / 3.0 * k_prev + rsv / 3.0
        d_prev = 2.0 / 3.0 * d_prev + k_prev / 3.0
        k[i], d[i] = k_prev, d_prev
    return k, d


def _rsi_wilder(close: pd.Series) -> float:
    diff = close.diff().to_numpy()[1:]
    if len(diff) < RSI_N:
        return float("nan")
    gains = np.clip(diff, 0.0, None)
    losses = np.clip(-diff, 0.0, None)
    avg_g = float(gains[:RSI_N].mean())
    avg_l = float(losses[:RSI_N].mean())
    for i in range(RSI_N, len(diff)):
        avg_g = (avg_g * (RSI_N - 1) + gains[i]) / RSI_N
        avg_l = (avg_l * (RSI_N - 1) + losses[i]) / RSI_N
    if avg_l == 0.0:
        return 100.0 if avg_g > 0.0 else 50.0
    return 100.0 - 100.0 / (1.0 + avg_g / avg_l)


def _icln_signal(close: pd.Series) -> bool:
    fast = close.rolling(SMA_FAST).mean().to_numpy()
    slow = close.rolling(SMA_SLOW).mean().to_numpy()
    ma_cross = bool(
        len(close) > SMA_SLOW
        and fast[-1] > slow[-1]
        and fast[-2] <= slow[-2]
    )
    k, d = _stochastic_kd(close)
    kd_cross = bool(
        len(close) >= 2
        and not np.isnan(k[-2])
        and k[-1] > d[-1]
        and k[-2] <= d[-2]
    )
    return ma_cross or kd_cross


def _ixc_signal(close: pd.Series) -> bool:
    k, _ = _stochastic_kd(close)
    rsi = _rsi_wilder(close)
    k_hit = bool(not np.isnan(k[-1]) and k[-1] <= K_OVERSOLD)
    rsi_hit = bool(not np.isnan(rsi) and rsi <= RSI_OVERSOLD)
    return k_hit or rsi_hit


class Strategy(BaseStrategy):
    universe = ["ICLN", "IXC"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        signals = {
            "ICLN": _icln_signal(prices["ICLN"]),
            "IXC": _ixc_signal(prices["IXC"]),
        }
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            if ctx.holdings.get(t, 0.0) != 0.0:
                if ctx.sessions_held(t, prices) >= HOLD_SESSIONS:
                    out[t] = 0.0
                    changed = True
                else:
                    out[t] = None
            elif signals[t]:
                out[t] = SLEEVE
                changed = True
            else:
                out[t] = None
        return out if changed else None
