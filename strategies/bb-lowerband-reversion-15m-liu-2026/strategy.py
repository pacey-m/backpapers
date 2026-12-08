"""Bollinger lower-band rebound longs on 15-minute crypto bars in six UTC hours.

Paper: Liu, J. and DeepSeek Harness (2026), "A Bollinger-Band Mean-Reversion
Long Strategy on 15-Minute OKX Perpetual Futures: Signal Construction, Quality
Tiers, and Out-of-Sample Decay", Zenodo. doi:10.5281/zenodo.24807120

Rules (meta.json "rules"):
1. Data: for each of BTC-USD, ETH-USD and LTC-USD, build 15-minute OHLCV bars
   (UTC, aligned to :00/:15/:30/:45) from 1-minute bars. A bar is labelled by
   its open time. Use only fully closed bars.
2. Decision times: every 15 minutes, 00:15, 00:30, ..., 23:45 and 'close'
   (24:00 UTC). At each decision time the latest closed bar t is the one that
   just ended. Orders fill one minute later.
3. Indicators on bar t, per coin. Bollinger: MB = mean of the last 40 closes,
   sigma = population standard deviation of those 40 closes, LB = MB - 2*sigma.
   RSI(14) with Wilder smoothing of gains and losses. ATR(14) with Wilder
   smoothing, where TR = max(H-L, |H-Cprev|, |L-Cprev|). KDJ(5,3,3):
   RSV = 100*(C - lowest low of the last 5 bars)/(highest high of the last 5
   bars - lowest low of the last 5 bars), K = 2/3*Kprev + 1/3*RSV,
   D = 2/3*Dprev + 1/3*K, with K and D seeded at 50. 24h return
   R24 = C_t / C_{t-96} - 1. Volume ratio VR = V_t / mean(V_{t-19..t}).
4. Entry conditions, all required, evaluated only if the coin has no open
   position: (1) the UTC hour of bar t's open time is in {1, 7, 8, 19, 21, 23};
   (2) C_{t-1} < LB_{t-1}, C_{t-1} < O_{t-1} and C_t > C_{t-1};
   (3) RSI14_t >= 37.9; (4) R24 <= -2.60%; (5) K_t > D_t;
   (6) 0.3% <= ATR14_t / C_t <= 2.0%; (7) delta = clip(0.8*ATR14_t, 0.004*C_t,
   0.015*C_t), and delta/C_t >= 0.5% is required.
5. Quality score: depth = max(0, (LB_t - C_t)/C_t*100);
   score = depth*100 + min(VR, 3)*10. Tiers: Q1 < 7.5; Q2 [7.5, 10);
   Q3 [10, 13.7); Q4 [13.7, 18.7); Q5 >= 18.7.
6. Volume cross-check: Q1 VR < 0.75; Q2 0.75 <= VR < 1.0; Q3 1.0 <= VR < 1.37;
   Q4 1.37 <= VR < 1.87. Otherwise skip. Always skip Q5.
7. Position size (fraction of NAV per coin): Q1 0.2, Q2 1/3, Q3 1/3, Q4 2/3.
8. Take-profit multiple R: Q1 3.0, Q2 2.0, Q3 2.5, Q4 2.0. E = C_t,
   stop = E - delta, target = E + R*delta.
9. Exits are checked at every later decision time on the latest closed bar:
   low <= stop -> close (checked first); else high >= target -> close; else
   after 60 bars (15 hours) since entry -> close. Fills one minute later.
10. Uninvested capital stays in cash. Coins are managed independently. Long only.

Implementation notes
* bar = "15Min"; the engine indexes bars by END time, so bar t's open time
  (its label) is index - 15 minutes and the hour filter uses that open hour.
  The bar ending at 24:00 ("close" decision) opened at 23:45, hour 23.
* No state is kept between calls. Stop and target are recomputed at each later
  decision from the signal bar: the last bar ending at or before
  ctx.entry_date. All indicators are computed on a fixed slice of the
  WINDOW = 600 bars ending at the evaluated bar, so the values (tier, delta,
  stop, target) at an exit check are identical to those at entry.
  lookback = 700 leaves room for the 60-bar holding period.
* Wilder smoothing (RSI, ATR) is an exponential average with alpha = 1/14
  seeded at the first value of the slice; after ~600 bars the seed no longer
  matters. KDJ: K and D seeded at 50, starting at the first bar with a full
  5-bar range; RSV = 50 when the 5-bar high equals the 5-bar low.
* A coin is skipped for entry if its slice has any missing value, irregular
  15-minute spacing, a zero-range signal bar, or zero mean volume.
* Bars held = closed bars after entry (ctx.sessions_held); exit when >= 60.
  If the signal levels cannot be recomputed for a held position, it is closed.
* Stops and targets are checked on closed bars only and filled at market one
  minute after the decision (not at the stop/target price).
* Returns None when nothing enters or exits; untouched coins get None (keep).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = ["BTC-USD", "ETH-USD", "LTC-USD"]
WINDOW = 600
BB_LEN = 40
BB_K = 2.0
RSI_LEN = 14
ATR_LEN = 14
KDJ_LEN = 5
R24_BARS = 96
VOL_LEN = 20
ENTRY_HOURS = {1, 7, 8, 19, 21, 23}
RSI_MIN = 37.9
R24_MAX = -0.026
ATR_MIN, ATR_MAX = 0.003, 0.020
DELTA_ATR = 0.8
DELTA_LO, DELTA_HI = 0.004, 0.015
DELTA_MIN = 0.005
MAX_BARS = 60
BAR = pd.Timedelta(minutes=15)

# (score_lo, score_hi, vr_lo, vr_hi, weight, take-profit multiple)
TIERS = [
    (-np.inf, 7.5, -np.inf, 0.75, 0.2, 3.0),
    (7.5, 10.0, 0.75, 1.0, 1.0 / 3.0, 2.0),
    (10.0, 13.7, 1.0, 1.37, 1.0 / 3.0, 2.5),
    (13.7, 18.7, 1.37, 1.87, 2.0 / 3.0, 2.0),
]

DECISION_TIMES = [
    f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 15, 30, 45) if (h, m) != (0, 0)
] + ["close"]


def _wilder(x: np.ndarray, n: int) -> np.ndarray:
    return pd.Series(x).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()


def _seeded(x: np.ndarray, seed: float) -> np.ndarray:
    s = np.concatenate([[seed], x])
    return pd.Series(s).ewm(alpha=1.0 / 3.0, adjust=False).mean().to_numpy()[1:]


def _evaluate(prices: pd.DataFrame, tk: str, pos: int) -> tuple[float, float, float] | None:
    """Entry conditions 2-7 and tiers on the WINDOW bars ending at row pos.

    Returns (weight, stop, target) or None if no valid signal.
    """
    if pos < WINDOW - 1:
        return None
    lo_i, hi_i = pos - WINDOW + 1, pos + 1
    idx = prices.index[lo_i:hi_i]
    if not bool(((idx[1:] - idx[:-1]) == BAR).all()):
        return None
    o = prices["open"][tk].to_numpy(dtype=float)[lo_i:hi_i]
    h = prices["high"][tk].to_numpy(dtype=float)[lo_i:hi_i]
    l = prices["low"][tk].to_numpy(dtype=float)[lo_i:hi_i]
    c = prices["close"][tk].to_numpy(dtype=float)[lo_i:hi_i]
    v = prices["volume"][tk].to_numpy(dtype=float)[lo_i:hi_i]
    if not all(np.isfinite(a).all() for a in (o, h, l, c, v)):
        return None
    if (c <= 0).any() or h[-1] <= l[-1]:
        return None

    c_t, c_p = c[-1], c[-2]
    # (2) bearish previous bar below its lower band, then a higher close
    prev = c[-BB_LEN - 1:-1]
    lb_prev = prev.mean() - BB_K * prev.std()
    if not (c_p < lb_prev and c_p < o[-2] and c_t > c_p):
        return None
    # (4) 24h return
    if c_t / c[-1 - R24_BARS] - 1.0 > R24_MAX:
        return None
    # (3) RSI(14), Wilder
    diff = np.diff(c)
    avg_gain = _wilder(np.maximum(diff, 0.0), RSI_LEN)[-1]
    avg_loss = _wilder(np.maximum(-diff, 0.0), RSI_LEN)[-1]
    rsi = 100.0 if avg_loss <= 0 else 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)
    if rsi < RSI_MIN:
        return None
    # (5) KDJ(5,3,3)
    hh = pd.Series(h).rolling(KDJ_LEN).max().to_numpy()[KDJ_LEN - 1:]
    ll = pd.Series(l).rolling(KDJ_LEN).min().to_numpy()[KDJ_LEN - 1:]
    rng = hh - ll
    safe = np.where(rng > 0, rng, 1.0)
    rsv = np.where(rng > 0, 100.0 * (c[KDJ_LEN - 1:] - ll) / safe, 50.0)
    k = _seeded(rsv, 50.0)
    d = _seeded(k, 50.0)
    if not k[-1] > d[-1]:
        return None
    # (6) ATR(14), Wilder
    c_prev = c[:-1]
    tr = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c_prev), np.abs(l[1:] - c_prev)))
    atr = _wilder(tr, ATR_LEN)[-1]
    if not (ATR_MIN <= atr / c_t <= ATR_MAX):
        return None
    # (7) stop distance
    delta = min(max(DELTA_ATR * atr, DELTA_LO * c_t), DELTA_HI * c_t)
    if delta / c_t < DELTA_MIN:
        return None
    # Quality score, tier and volume cross-check
    last = c[-BB_LEN:]
    lb_t = last.mean() - BB_K * last.std()
    vmean = v[-VOL_LEN:].mean()
    if vmean <= 0:
        return None
    vr = v[-1] / vmean
    depth = max(0.0, (lb_t - c_t) / c_t * 100.0)
    score = depth * 100.0 + min(vr, 3.0) * 10.0
    for s_lo, s_hi, v_lo, v_hi, weight, r_mult in TIERS:
        if s_lo <= score < s_hi:
            if v_lo <= vr < v_hi:
                return weight, c_t - delta, c_t + r_mult * delta
            return None
    return None  # Q5


class Strategy(BaseStrategy):
    universe = COINS
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        n = len(prices)
        if n == 0:
            return None
        out: dict[str, float | None] = {}
        changed = False
        for tk in self.universe:
            if ctx.holdings.get(tk, 0.0) != 0.0:
                entered = ctx.entry_date.get(tk)
                levels = None
                if entered is not None:
                    sig_pos = int(prices.index.searchsorted(entered, side="right")) - 1
                    if 0 <= sig_pos < n - 1:
                        levels = _evaluate(prices, tk, sig_pos)
                close_now = levels is None
                if not close_now:
                    _, stop, target = levels
                    low = float(prices["low"][tk].iloc[-1])
                    high = float(prices["high"][tk].iloc[-1])
                    if np.isfinite(low) and low <= stop:
                        close_now = True
                    elif np.isfinite(high) and high >= target:
                        close_now = True
                    elif ctx.sessions_held(tk, prices) >= MAX_BARS:
                        close_now = True
                if close_now:
                    out[tk] = 0.0
                    changed = True
                else:
                    out[tk] = None
            else:
                open_hour = (prices.index[-1] - BAR).hour
                sig = _evaluate(prices, tk, n - 1) if open_hour in ENTRY_HOURS else None
                if sig is not None:
                    out[tk] = float(sig[0])
                    changed = True
                else:
                    out[tk] = None
        return out if changed else None
