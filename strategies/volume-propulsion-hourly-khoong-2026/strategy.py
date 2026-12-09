"""Beta-adjusted volume propulsion on hourly bars.

Paper: Khoong, W. H. (2026), "Novel Physics-Inspired Trading Signals from OHLCV
Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume
Propulsion", arXiv:2612.08094.

Rules (meta.json "rules"):
1. Data: 60-minute OHLCV bars, regular hours only, for each stock and for SPY.
   Bars are anchored at 09:30 (09:30-10:30, ..., 14:30-15:30, then a final
   half-hour bar 15:30-16:00), so there are 7 bars per session. All lookbacks
   count bars continuously across sessions. Stock and SPY bars are aligned by
   timestamp.
2. Decision times: after each bar completes, i.e. at 10:30, 11:30, 12:30,
   13:30, 14:30, 15:30 and 'close'. Orders fill one minute later; a decision at
   'close' fills at the next session's open.
3. Parameters, fixed at the paper's baseline: N = 20 bars, g_in = 0.75,
   g_out = 0, maximum hold = 60 bars, stop-loss = 10%.
4. For each bar t, compute the log return r_t = ln(C_t / C_{t-1}) for the stock
   and for SPY. The bar is an up bar (U_t = 1) if C_t > C_{t-1}.
5. Candle location: b_t = clip((C_t - O_t) / (H_t - L_t), -1, 1). It is
   undefined if H_t = L_t.
6. Relative volume: v_t = V_t / median(V_{t-20}, ..., V_{t-1}), the median over
   the 20 previous bars. It is undefined if that median is 0.
7. Thrust: q_t = b_t * ln(1 + min(v_t, 5)).
8. Standardised thrust: F_t = mean(q_{t-19..t}) / sample std(q_{t-19..t}),
   over the last 20 bars including t. It is undefined if any q in the window is
   undefined or the std is 0.
9. Prior beta: beta_t = cov(r_stock, r_SPY) / var(r_SPY), using sample moments
   of the paired returns over bars t-60..t-1 (current bar excluded). At least
   40 valid pairs are required. The result is clipped to [-2, 3].
10. Normalised SPY drift: W_t = sum(r_SPY over t-19..t) /
    (sample std(r_SPY over t-20..t-1) * sqrt(20)).
11. Net propulsion: G_t = F_t - beta_t * W_t. If any input is undefined, G_t is
    undefined and no entry is made on that bar; an existing position still
    follows the exit rules below that can be evaluated.
12. Entry (stock flat): go long with weight 1/6 of NAV if G_t >= 0.75, F_t > 0
    and U_t = 1.
13. Exit (stock long): set the weight to 0 if any of these holds: G_t <= 0
    (when defined); U_t = 0 (the bar closed flat or down); the position has
    been held for 60 bars or more since the entry fill; or the latest bar close
    is at or below 0.90 times the entry price.
14. Otherwise leave the position unchanged. Each stock is handled
    independently. Slices of flat stocks stay in uninvested cash (no interest).
    SPY's weight is always 0. Gross exposure never exceeds 1.

Implementation notes
* bar = "60Min"; the engine's bars never span sessions and the last bar of a
  day ends at the close, which gives the 09:30-anchored hourly bars with a final
  half-hour bar. The decision at each listed time uses the bar ending at that
  time. As a guard against evaluating the same bar twice, a decision whose
  latest bar does not end at the decision time (same date, hour and minute)
  changes nothing.
* Bars are aligned by timestamp through the shared index of ``prices``; a
  missing stock or SPY value makes the dependent quantities undefined (NaN).
  If C_t or C_{t-1} is missing, U_t is treated as undefined: no entry and no
  U-based exit on that bar.
* The first bar of a session's return is measured from the previous session's
  last close (consecutive bars, overnight gap included).
* Sample statistics use ddof=1 throughout.
* The hold count is ctx.sessions_held: bars completed after the entry fill
  (0 at the fill, +1 at every later decision). The stop is checked on bar
  closes only, at the decision times, against ctx.entry_price.
* Only stocks whose state changes get a weight; the others are kept (None),
  and if no stock changes the whole call returns None.
* lookback = 100 bars covers the 62 bars needed by the beta window (61 returns)
  and the 40 bars needed by the thrust window.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STOCKS = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "TSLA"]
MARKET = "SPY"
N = 20
VOL_WINDOW = 20
VOL_CAP = 5.0
BETA_WINDOW = 60
BETA_MIN_PAIRS = 40
BETA_MIN, BETA_MAX = -2.0, 3.0
G_IN = 0.75
G_OUT = 0.0
MAX_HOLD = 60
STOP = 0.10
SLICE = 1.0 / 6.0


def _net_propulsion(o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray,
                    v: np.ndarray, cs: np.ndarray) -> tuple[float | None, float | None]:
    """Return (G_t, F_t) for the last bar, None where undefined."""
    n = len(c)
    if n < BETA_WINDOW + 2 or n < N + VOL_WINDOW:
        return None, None
    with np.errstate(divide="ignore", invalid="ignore"):
        # Thrust q over the last N bars.
        q = np.empty(N)
        for j in range(N):
            k = n - N + j
            rng = h[k] - l[k]
            past_v = v[k - VOL_WINDOW:k]
            if not (np.isfinite(rng) and rng != 0.0 and np.isfinite(c[k])
                    and np.isfinite(o[k]) and np.isfinite(v[k])
                    and np.all(np.isfinite(past_v))):
                return None, None
            med = float(np.median(past_v))
            if med == 0.0:
                return None, None
            b = min(max((c[k] - o[k]) / rng, -1.0), 1.0)
            rel_v = v[k] / med
            q[j] = b * math.log1p(min(rel_v, VOL_CAP))
        q_std = float(np.std(q, ddof=1))
        if not np.isfinite(q_std) or q_std == 0.0:
            return None, None
        f = float(np.mean(q)) / q_std

        # Log returns; r[i] belongs to bar i+1, r[-1] to bar t.
        r = np.log(c[1:] / c[:-1])
        rs = np.log(cs[1:] / cs[:-1])

        # Prior beta over bars t-60..t-1.
        rb, rsb = r[-BETA_WINDOW - 1:-1], rs[-BETA_WINDOW - 1:-1]
        ok = np.isfinite(rb) & np.isfinite(rsb)
        if int(ok.sum()) < BETA_MIN_PAIRS:
            return None, f
        x, y = rb[ok], rsb[ok]
        var_m = float(np.var(y, ddof=1))
        if not np.isfinite(var_m) or var_m == 0.0:
            return None, f
        cov = float(np.sum((x - x.mean()) * (y - y.mean()))) / (len(x) - 1)
        beta = min(max(cov / var_m, BETA_MIN), BETA_MAX)

        # Normalised SPY drift.
        drift = rs[-N:]
        hist = rs[-N - 1:-1]
        if not (np.all(np.isfinite(drift)) and np.all(np.isfinite(hist))):
            return None, f
        sd = float(np.std(hist, ddof=1))
        if not np.isfinite(sd) or sd == 0.0:
            return None, f
        w = float(np.sum(drift)) / (sd * math.sqrt(N))

    g = f - beta * w
    if not np.isfinite(g):
        return None, f
    return g, f


class Strategy(BaseStrategy):
    universe = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "TSLA", "SPY"]
    rebalance = "I"
    decision_times = ["10:30", "11:30", "12:30", "13:30", "14:30", "15:30", "close"]
    bar = "60Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if len(prices) < 2 or ctx.time is None:
            return None
        last = prices.index[-1]
        now = pd.Timestamp(ctx.time)
        if (last.date(), last.hour, last.minute) != (now.date(), now.hour, now.minute):
            return None  # latest bar does not end at this decision: nothing new

        cs = prices["close"][MARKET].to_numpy(dtype=float)
        out: dict[str, float | None] = {t: None for t in self.universe}
        changed = False

        for tk in STOCKS:
            o = prices["open"][tk].to_numpy(dtype=float)
            h = prices["high"][tk].to_numpy(dtype=float)
            l = prices["low"][tk].to_numpy(dtype=float)
            c = prices["close"][tk].to_numpy(dtype=float)
            v = prices["volume"][tk].to_numpy(dtype=float)

            up: bool | None = None
            if np.isfinite(c[-1]) and np.isfinite(c[-2]):
                up = bool(c[-1] > c[-2])
            g, f = _net_propulsion(o, h, l, c, v, cs)

            held = ctx.holdings.get(tk, 0.0) > 0.0
            if held:
                exit_now = False
                if g is not None and g <= G_OUT:
                    exit_now = True
                if up is False:
                    exit_now = True
                if ctx.sessions_held(tk, prices) >= MAX_HOLD:
                    exit_now = True
                entry_px = ctx.entry_price.get(tk)
                if (entry_px is not None and entry_px > 0.0 and np.isfinite(c[-1])
                        and c[-1] <= (1.0 - STOP) * entry_px):
                    exit_now = True
                if exit_now:
                    out[tk] = 0.0
                    changed = True
            else:
                if g is not None and f is not None and up is True and g >= G_IN and f > 0.0:
                    out[tk] = SLICE
                    changed = True

        if not changed:
            return None
        out[MARKET] = None if ctx.holdings.get(MARKET, 0.0) == 0.0 else 0.0
        return out
