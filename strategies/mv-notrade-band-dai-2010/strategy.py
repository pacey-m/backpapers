"""Mean-variance target investing with a no-trade band.

Paper: Dai, M., Xu, Z. Q. and Zhou, X. Y. (2010), "Continuous-Time Markowitz's
Model with Transaction Costs", SIAM Journal on Financial Mathematics.
doi:10.1137/080742889, arXiv:0906.0678

Rules (meta.json "rules"):
1. Fixed model constants: stock drift alpha = 0.15, riskless rate r = 0.05,
   volatility sigma = 0.20, proportional buy and sell costs lambda = mu = 0.02,
   horizon T = 2 years, target multiplier l = 2.3690. Not re-estimated.
2. A new two-year cycle starts at the first session of every even-numbered year.
   Time t is the number of sessions since that first session divided by 252,
   capped at 2. At the start of a cycle, model wealth n = 1 and stock fraction
   s = 0.
3. Compute v(t,x), x < 0, backward from v(T,x) = x + 1 - mu. Use z = ln(-x) and
   u(t,z) = v(t,x) on a uniform z grid of 401 points from ln(1.05) to ln(60),
   with 4000 equal explicit time steps over [0, T].
4. Each backward step: u_new = u + dt * [ (sigma^2/2) u_zz
   - (alpha - r + sigma^2/2) u_z + (alpha - r + sigma^2) u
   - sigma^2 (u_z^2/u + 2 e^z u_z/u - 2 e^z) ], central differences. Then clip
   u_new to [ -e^z + 1 - mu, -e^z + 1 + lambda ].
5. At z = ln(1.05), u = -e^z + 1 - mu. At z = ln(60), u_last = u_second_last
   - (e^(z_last) - e^(z_second_last)), then clipped to the same interval.
6. Sell boundary x_s(t) = -e^(z_s), z_s the largest z of the unbroken run of
   grid points from the lower edge at which u equals its lower limit (tolerance
   1e-10). Buy boundary x_b(t) = -e^(z_b), z_b the smallest z at which u equals
   its upper limit. No buy region if no point reaches the upper limit, or if
   t >= T - ln((1 + lambda)/(1 - mu))/(alpha - r).
7. Gap to target: g = l * exp(-r (T - t)) / n - 1.
8. s_low = g / (-x_b(t) - 1), or 0 without a buy region. s_high =
   g / (-x_s(t) - 1). If g <= 0, both are 0. Both are capped at 2.0 and floored
   at 0.
9. At each daily close, if s < s_low set s = s_low; if s > s_high set
   s = s_high; otherwise do not trade.
10. On a trade: SPY = s, BIL = max(0, 1 - s). Inside the band return "no
    change". On the first session of each cycle, always return the new weights.
11. State is rebuilt on every decision by replaying the current cycle with
    adjusted closes: port = s * r_SPY + max(0, 1 - s) * r_BIL;
    n = n * (1 + port); s = s * (1 + r_SPY) / (1 + port); then apply the band.
    Trading costs, financing costs and the execution delay are ignored in the
    replay.
12. The strategy is long SPY almost all the time, often leveraged early in a
    cycle, and flat only if the target gap closes.

Implementation notes
* The boundaries are computed once, when the module is loaded, and are constants.
  They are indexed by calendar time t and looked up at the nearest time step.
* At t = T exactly, u is the terminal condition, so by rule 6 the sell boundary
  is at the far edge of the grid (x_s = -60). Only a cycle with 505 sessions
  reaches t = T.
* If nothing is held when the strategy is called (the engine's first decision,
  which can fall mid-cycle), the replayed weights are returned instead of "no
  change".
* lookback = 520 sessions holds a whole cycle (at most about 505) plus at least
  one earlier session, which confirms where the cycle starts. If it does not,
  nothing is traded.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ALPHA = 0.15
RATE = 0.05
SIGMA = 0.20
BUY_COST = 0.02
SELL_COST = 0.02
HORIZON = 2.0
TARGET_MULTIPLIER = 2.3690
SESSIONS_PER_YEAR = 252
MAX_STOCK = 2.0

X_NEAR = 1.05
X_FAR = 60.0
Z_POINTS = 401
TIME_STEPS = 4000
DT = HORIZON / TIME_STEPS
TOLERANCE = 1e-10
BUY_CUTOFF = HORIZON - math.log((1.0 + BUY_COST) / (1.0 - SELL_COST)) / (ALPHA - RATE)


def _solve_boundaries() -> tuple[np.ndarray, np.ndarray]:
    """x_s and x_b at every time step k (t = k * DT); NaN = no buy region."""
    z = np.linspace(math.log(X_NEAR), math.log(X_FAR), Z_POINTS)
    dz = float(z[1] - z[0])
    ez = np.exp(z)
    lower = -ez + 1.0 - SELL_COST
    upper = -ez + 1.0 + BUY_COST
    var = SIGMA ** 2

    x_sell = np.full(TIME_STEPS + 1, np.nan)
    x_buy = np.full(TIME_STEPS + 1, np.nan)
    u = lower.copy()
    for k in range(TIME_STEPS, -1, -1):
        if k < TIME_STEPS:
            mid = u[1:-1]
            u_z = (u[2:] - u[:-2]) / (2.0 * dz)
            u_zz = (u[2:] - 2.0 * mid + u[:-2]) / dz ** 2
            rhs = (
                0.5 * var * u_zz
                - (ALPHA - RATE + 0.5 * var) * u_z
                + (ALPHA - RATE + var) * mid
                - var * (u_z ** 2 / mid + 2.0 * ez[1:-1] * u_z / mid - 2.0 * ez[1:-1])
            )
            new = lower.copy()  # sets the lower z edge
            new[1:-1] = np.clip(mid + DT * rhs, lower[1:-1], upper[1:-1])
            new[-1] = np.clip(new[-2] - (ez[-1] - ez[-2]), lower[-1], upper[-1])
            u = new

        at_lower = np.abs(u - lower) <= TOLERANCE
        run_end = Z_POINTS - 1 if at_lower.all() else int(np.argmin(at_lower)) - 1
        x_sell[k] = -ez[run_end]

        at_upper = np.flatnonzero(np.abs(u - upper) <= TOLERANCE)
        if at_upper.size:
            x_buy[k] = -ez[at_upper[0]]
    return x_sell, x_buy


X_SELL, X_BUY = _solve_boundaries()


def _band(t: float, wealth: float) -> tuple[float, float]:
    """(s_low, s_high) at cycle time t with model wealth ``wealth``."""
    gap = TARGET_MULTIPLIER * math.exp(-RATE * (HORIZON - t)) / wealth - 1.0
    if gap <= 0.0:
        return 0.0, 0.0
    k = int(round(t / DT))
    s_high = gap / (-float(X_SELL[k]) - 1.0)
    x_buy = float(X_BUY[k])
    if t >= BUY_CUTOFF or math.isnan(x_buy):
        s_low = 0.0
    else:
        s_low = gap / (-x_buy - 1.0)
    return (
        max(0.0, min(s_low, MAX_STOCK)),
        max(0.0, min(s_high, MAX_STOCK)),
    )


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL"]
    rebalance = "D"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        cycle_year = ctx.date.year - ctx.date.year % 2
        start = int((prices.index.year < cycle_year).sum())
        if start == 0:
            return None

        closes = prices[["SPY", "BIL"]].to_numpy(dtype=float)[start:]
        returns = closes[1:] / closes[:-1] - 1.0

        wealth = 1.0
        stock = 0.0
        traded = False
        for i in range(len(closes)):
            if i > 0:
                r_spy = float(returns[i - 1, 0])
                r_bil = float(returns[i - 1, 1])
                port = stock * r_spy + max(0.0, 1.0 - stock) * r_bil
                wealth *= 1.0 + port
                stock *= (1.0 + r_spy) / (1.0 + port)
            t = min(i / SESSIONS_PER_YEAR, HORIZON)
            s_low, s_high = _band(t, wealth)
            traded = stock < s_low or stock > s_high
            stock = min(max(stock, s_low), s_high)

        first_session = len(closes) == 1
        if not (traded or first_session or not ctx.holdings):
            return None
        return {"SPY": float(stock), "BIL": float(max(0.0, 1.0 - stock))}
