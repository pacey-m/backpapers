"""Oscillator Well: intraday volatility-scaled dip rebound on large-cap stocks.

Paper: Khoong, W. H. (2026), "Novel Physics-Inspired Trading Signals from OHLCV
Data: Acceleration, Relative Rebound, Critical Slowing, Consensus, and Volume
Propulsion", arXiv:2612.08094.

Rules (meta.json "rules"):
1. Data: regular-hours 30-minute bars (09:30-16:00 ET) for each of the six
   stocks. Bars are indexed consecutively across days: overnight gaps are
   ignored and the previous day's bars count in the lookback.
2. Decision times: at the completion of each 30-minute bar, i.e. 10:00, 10:30,
   ..., 15:30 and 'close' (16:00). Orders fill one minute later; a decision at
   'close' fills at the next session's open.
3. Parameters (paper baseline): N = 40 bars, z_in = 1.5, z_out = 0.25, maximum
   holding time 3N = 120 bars, stop-loss 10%.
4. For each stock at the just-completed bar t: x = log(close);
   r_t = x_t - x_{t-1}; mu_t = mean of x_{t-1}..x_{t-N} (excludes the current
   bar); sigma_t = sample standard deviation (ddof=1) of r_{t-N}..r_{t-1};
   z_t = (x_t - mu_t) / (sigma_t * sqrt(N)); nu_t = z_t - z_{t-1}, where z_{t-1}
   is computed the same way at bar t-1; up-bar flag U_t = 1 if
   close_t > close_{t-1}, else 0.
5. Entry, when flat: go long the stock's slice if z_t <= -1.5 and nu_t > 0 and
   U_t = 1. If z_t or z_{t-1} is undefined (not enough history, or sigma = 0),
   there is no entry.
6. Exit, when long: close the slice if z_t >= -0.25, or U_t = 0 (the bar closed
   flat or down), or the position has been held 120 bars or more, or the bar's
   close is at least 10% below the entry price (stop checked only at decision
   times).
7. Sizing: each stock's slice is 1/6 of NAV when long and 0 when flat. Gross
   exposure is at most 100%, never short, and unused capital stays in cash
   earning nothing.

Implementation notes
* Decision times "10:00" ... "15:30" plus "close": each sees the just-completed
  30-minute bar as the last row of ``prices`` (on early-close days the clock
  times after the close are skipped and "close" sees the session's last bar).
* Long/flat state, entry price and bars held come from ``ctx.holdings``,
  ``ctx.entry_price`` and ``ctx.sessions_held`` (completed 30-minute bars whose
  end is after the entry fill). lookback = 160 bars so the holding count can
  reach 120 and z_{t-1} has its N+3 closes.
* The stop is close-based: exit when close_t <= 0.9 * entry price, checked at
  decision times only.
* Undefined features: when flat there is no entry; when long the U_t, stop and
  max-hold exits still apply, and the z exit applies only when z_t is defined.
* Stocks whose state does not change get ``None`` (keep); if no stock changes,
  the method returns ``None`` so nothing is traded.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N = 40
Z_IN = 1.5
Z_OUT = 0.25
MAX_HOLD_BARS = 3 * N
STOP_LOSS = 0.10
SLICE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["AAPL", "AMZN", "META", "NFLX", "NVDA", "TSLA"]
    rebalance = "I"
    decision_times = [
        "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00",
        "13:30", "14:00", "14:30", "15:00", "15:30", "close",
    ]
    bar = "30Min"
    fields = ["close"]
    lookback = 160

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        x = np.log(prices.where(prices > 0))
        mu = x.shift(1).rolling(N).mean()
        r = x.diff()
        sigma = r.shift(1).rolling(N).std(ddof=1)
        sigma = sigma.where(sigma > 0)
        z = (x - mu) / (sigma * math.sqrt(N))

        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            col = prices[t]
            c_now = float(col.iloc[-1])
            c_prev = float(col.iloc[-2]) if len(col) >= 2 else float("nan")
            z_now = float(z[t].iloc[-1])
            z_prev = float(z[t].iloc[-2]) if len(z) >= 2 else float("nan")
            up_defined = math.isfinite(c_now) and math.isfinite(c_prev)
            up = up_defined and c_now > c_prev
            held = ctx.holdings.get(t, 0.0) > 0.0

            if held:
                exit_now = False
                if math.isfinite(z_now) and z_now >= -Z_OUT:
                    exit_now = True
                if up_defined and not up:
                    exit_now = True
                if ctx.sessions_held(t, prices) >= MAX_HOLD_BARS:
                    exit_now = True
                entry = ctx.entry_price.get(t)
                if (entry is not None and entry > 0 and math.isfinite(c_now)
                        and c_now <= entry * (1.0 - STOP_LOSS)):
                    exit_now = True
                if exit_now:
                    out[t] = 0.0
                    changed = True
                else:
                    out[t] = None
            else:
                if (math.isfinite(z_now) and math.isfinite(z_prev) and up
                        and z_now <= -Z_IN and (z_now - z_prev) > 0.0):
                    out[t] = SLICE
                    changed = True
                else:
                    out[t] = None

        return out if changed else None
