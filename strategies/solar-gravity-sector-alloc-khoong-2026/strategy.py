"""Solar-System Gravity Sector Allocation (daily sector-ETF proxy).

Paper: Khoong, W. H. (2026), "Solar-System Gravity in Equity Portfolios: A
Hierarchical Market-State Allocation Framework", SSRN. doi:10.2139/ssrn.7796961

Rules (meta.json "rules"):
1. Weekly rebalance on the last session of the week. Assets: SPY (Sun, signal
   only, weight always 0) and nine sector ETFs (planets).
2. For each asset compute the 20-session return at every session over the
   available history. Standardize it by the mean and standard deviation of that
   20-day return over the trailing 250 sessions, giving momentum m.
3. Acceleration a = m(t) - m(t-5). State s = m + 0.5*a.
4. For each sector i compute distance d = |s_i - s_SPY|. Pull =
   sign(s_i * s_SPY) / (d^2 + 1.0), the softened direction-aware kernel. It is
   negative when the sector's state opposes the market's state.
5. Only sectors with positive pull AND s_i > 0 are eligible. If none are
   eligible, hold cash. Industry weights are proportional to pull among eligible
   sectors, normalized to sum to 1, with each capped at 35%. Redistribute the
   excess pro rata and leave any residual in cash.
6. Solar exposure budget E from SPY's 14-day RSI (Wilder): E = 1.0 if RSI is
   between 30 and 70; 0.5 if RSI is above 70; 0.75 if RSI is below 30.
7. Shock damping: if SPY's daily return in any of the last 5 sessions was below
   -2 times the standard deviation of its daily returns over the prior 60
   sessions, multiply E by 0.5.
8. Final target weight for each sector = E * its industry weight. Sum of weights
   is at most 1. Uninvested capital stays in cash earning nothing. No shorting.

Implementation notes
* The trailing 250-session window for standardization includes the current
  session (rolling(250) on the 20-session return series). Rows needed:
  20 + 250 + 5 = 275; lookback = 300.
* A NaN (or zero-std) state makes a sector ineligible; a NaN SPY state means
  cash.
* Cap redistribution is iterative: excess above 35% is spread pro rata (by
  pull) over the uncapped eligible sectors until none exceeds the cap; if every
  eligible sector is capped, the remainder stays in cash.
* RSI between 30 and 70 inclusive gives E = 1.0. Wilder smoothing is an EMA
  with alpha = 1/14 (adjust=False) over the window; RSI = 100 if there are no
  losses.
* Shock check covers the last 5 sessions including the decision date; each
  session's return is compared with the std of the 60 daily returns before it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SUN = "SPY"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
RET_WINDOW = 20
Z_WINDOW = 250
ACC_LAG = 5
ACC_COEF = 0.5
SOFTEN = 1.0
CAP = 0.35
RSI_PERIOD = 14
RSI_LOW, RSI_HIGH = 30.0, 70.0
E_HIGH, E_LOW = 0.5, 0.75
SHOCK_DAYS = 5
SHOCK_VOL_WINDOW = 60
SHOCK_MULT = 2.0
SHOCK_DAMP = 0.5


def _cap_weights(raw: dict[str, float]) -> dict[str, float]:
    total = sum(raw.values())
    w = {k: v / total for k, v in raw.items()}
    capped: set[str] = set()
    for _ in range(len(w) + 1):
        over = [k for k in w if k not in capped and w[k] > CAP + 1e-12]
        if not over:
            break
        excess = sum(w[k] - CAP for k in over)
        for k in over:
            w[k] = CAP
            capped.add(k)
        free = [k for k in w if k not in capped]
        free_pull = sum(raw[k] for k in free)
        if not free or free_pull <= 0.0:
            break  # residual stays in cash
        for k in free:
            w[k] += excess * raw[k] / free_pull
    return w


class Strategy(BaseStrategy):
    universe = [SUN] + SECTORS
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}

        # Momentum state s = m + 0.5 * (m(t) - m(t-5))
        r20 = prices / prices.shift(RET_WINDOW) - 1.0
        mu = r20.rolling(Z_WINDOW).mean()
        sd = r20.rolling(Z_WINDOW).std()
        m = (r20 - mu) / sd.where(sd > 0.0)
        state = (m + ACC_COEF * (m - m.shift(ACC_LAG))).iloc[-1]

        s_sun = float(state[SUN])
        if not np.isfinite(s_sun):
            return out

        pulls: dict[str, float] = {}
        for t in SECTORS:
            s_i = float(state[t])
            if not np.isfinite(s_i):
                continue
            d = abs(s_i - s_sun)
            pull = float(np.sign(s_i * s_sun)) / (d * d + SOFTEN)
            if pull > 0.0 and s_i > 0.0:
                pulls[t] = pull
        if not pulls:
            return out
        industry = _cap_weights(pulls)

        # Exposure budget from SPY's Wilder RSI
        spy = prices[SUN]
        delta = spy.diff()
        alpha = 1.0 / RSI_PERIOD
        avg_gain = float(delta.clip(lower=0.0).ewm(alpha=alpha, adjust=False).mean().iloc[-1])
        avg_loss = float((-delta).clip(lower=0.0).ewm(alpha=alpha, adjust=False).mean().iloc[-1])
        rsi = 100.0 if avg_loss <= 0.0 else 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)
        if rsi > RSI_HIGH:
            exposure = E_HIGH
        elif rsi < RSI_LOW:
            exposure = E_LOW
        else:
            exposure = 1.0

        # Shock damping
        ret = spy.pct_change()
        prior_sd = ret.rolling(SHOCK_VOL_WINDOW).std().shift(1)
        shock = (ret < -SHOCK_MULT * prior_sd).iloc[-SHOCK_DAYS:]
        if bool(shock.any()):
            exposure *= SHOCK_DAMP

        for t, w in industry.items():
            out[t] = float(exposure * w)
        return out
