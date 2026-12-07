"""Riding a Bubble: exit at a bubble-magnitude barrier.

Paper: Jarrow, R. A. and Kwok, S. S. M. (2026), "Riding a bubble: a study of
market-timing trading strategies", Quantitative Finance.
doi:10.1080/14697688.2026.2757149

Rules (meta.json "rules"):
1. Portfolio: five sleeves of 20% of NAV each, one per ETF (SPY, QQQ, XLK,
   IWM, EEM). Each sleeve is either fully long its ETF (weight 0.20) or in cash
   (weight 0). Cash earns nothing.
2. Decisions are made every session at the close, using adjusted daily closes.
3. Bubble test for each ETF on day t: (a) compute daily price differences
   d_s = P_s - P_{s-1}; (b) for every session s in the last 252 sessions ending
   at t, compute sigma_s as the standard deviation of the 21 differences ending
   at s, and Pbar_s as the mean of the 21 closes ending at s; (c) run an OLS
   regression of ln(sigma_s) on ln(Pbar_s) with an intercept over those 252
   observations; (d) the slope is alpha. The ETF is flagged as in a bubble
   when alpha > 1.
4. Bubble magnitude for each ETF on day t: M_t = P_t / SMA200_t - 1, where
   SMA200_t is the simple average of the last 200 closes including today.
5. Each sleeve starts in the INVESTED state (weight 0.20).
6. Exit rule: if a sleeve is INVESTED, its ETF is flagged as in a bubble
   (alpha > 1) and M_t >= 0.25, switch the sleeve to OUT (weight 0).
7. Re-entry rule: if a sleeve is OUT and M_t <= 0, switch it back to
   INVESTED (weight 0.20).
8. On days when no sleeve changes state, return no change and let positions
   drift. On a day when at least one sleeve changes state, return target
   weights of 0.20 for every INVESTED sleeve and 0 for every OUT sleeve.
9. No leverage and no short positions; the sum of weights is at most 1.

Implementation notes
* Sleeve state is read from ctx.holdings: a ticker held with a positive weight
  is INVESTED, otherwise OUT. No state is kept on self.
* When nothing at all is held (the first decision, or every sleeve OUT), the
  holdings cannot tell the two apart. The prior state is then rebuilt
  deterministically by replaying rules 5-7 over the price window (all sleeves
  INVESTED at its start), and the full target weights are returned. On the
  first decision this gives 0.20 per sleeve (rule 5). In the rare all-OUT case
  the replay is limited to the window, so an exit that happened before the
  window is not seen (a small, documented deviation).
* Regression: observations with a zero or non-finite sigma_s are dropped. The
  window must span 252 sessions of fully formed (sigma_s, Pbar_s), i.e. 273
  closes; while alpha or M_t is not computable the exit/re-entry rules do not
  fire and the sleeve keeps its state (INVESTED from the start).
* The rolling OLS slope is computed from rolling sums of x, y, x*y and x^2.
* lookback = 600 sessions: 273 for the test plus room for the replay.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVE = 0.20
VOL_WINDOW = 21
REG_WINDOW = 252
SMA_WINDOW = 200
ALPHA_BUBBLE = 1.0
EXIT_BARRIER = 0.25
REENTRY_LEVEL = 0.0


def _alpha(prices: pd.DataFrame) -> pd.DataFrame:
    """Rolling OLS slope of ln(sigma_s) on ln(Pbar_s) over REG_WINDOW sessions."""
    diffs = prices.diff()
    sigma = diffs.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).std()
    pbar = prices.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).mean()
    with np.errstate(divide="ignore", invalid="ignore"):
        x = np.log(pbar.where(pbar > 0))
        y = np.log(sigma.where(sigma > 0))
    formed = pbar.notna() & diffs.notna() & sigma.notna()
    valid = np.isfinite(x) & np.isfinite(y)
    xv = x.where(valid, 0.0)
    yv = y.where(valid, 0.0)
    roll = lambda s: s.rolling(REG_WINDOW, min_periods=REG_WINDOW).sum()  # noqa: E731
    n = roll(valid.astype(float))
    sx = roll(xv)
    sy = roll(yv)
    sxy = roll(xv * yv)
    sxx = roll(xv * xv)
    full = roll(formed.astype(float)) >= REG_WINDOW
    denom = n * sxx - sx * sx
    slope = (n * sxy - sx * sy) / denom.where(denom > 0)
    return slope.where(full & (n >= 2))


def _step(invested: bool, alpha: float, mag: float) -> bool:
    """Apply the exit / re-entry rules to one sleeve for one session."""
    if invested:
        if alpha > ALPHA_BUBBLE and mag >= EXIT_BARRIER:  # NaN -> False
            return False
        return True
    if mag <= REENTRY_LEVEL:  # NaN -> False
        return True
    return False


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "XLK", "IWM", "EEM"]
    rebalance = "D"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        alpha = _alpha(prices)
        sma = prices.rolling(SMA_WINDOW, min_periods=SMA_WINDOW).mean()
        mag = prices / sma - 1.0

        held_any = any(w > 0 for w in ctx.holdings.values())
        new_state: dict[str, bool] = {}
        flipped = False
        for t in self.universe:
            a = alpha[t].to_numpy()
            m = mag[t].to_numpy()
            if held_any:
                prev = ctx.holdings.get(t, 0.0) > 0
            else:
                prev = True
                for i in range(len(prices) - 1):
                    prev = _step(prev, float(a[i]), float(m[i]))
            new = _step(prev, float(a[-1]), float(m[-1]))
            new_state[t] = new
            flipped = flipped or (new != prev)

        if held_any and not flipped:
            return None
        return {t: (SLEEVE if new_state[t] else 0.0) for t in self.universe}
