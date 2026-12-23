"""Weekly Supertrend trend filter on cross-asset futures.

Paper: Agrawal, A. (2026), "Can a Weekly Trend Strategy Beat Buy and Hold on
Indian Equity Indices? Evidence from Data Between January 2017 and July 2026",
Zenodo. doi:10.5281/zenodo.23911438
(Applied here to five cross-asset US futures; our extension, not in the paper.)

Rules (meta.json "rules"):
1. Universe: ZN=F, GC=F, CL=F, 6E=F, ES=F (front contracts, back-adjusted).
   Decide on the last session of each week; trades execute at the next
   session's close.
2. Build weekly closes: the close on the last session of each week. Work on
   natural logs of the weekly closes, c_t.
3. ATR proxy: the true range is replaced by the absolute weekly change
   |c_t - c_{t-1}|. ATR is Wilder-smoothed over 35 weeks: the first value is
   the simple mean of the first 35 absolute changes, then
   ATR_t = (34*ATR_{t-1} + |c_t - c_{t-1}|)/35.
4. Supertrend (multiple m = 4, applied to the close-only ATR):
   basic_upper = c_t + m*ATR_t and basic_lower = c_t - m*ATR_t.
   final_lower_t = max(basic_lower_t, final_lower_{t-1}) if c_{t-1} > final_lower_{t-1},
   else basic_lower_t.
   final_upper_t = min(basic_upper_t, final_upper_{t-1}) if c_{t-1} < final_upper_{t-1},
   else basic_upper_t.
5. Trend state: start in uptrend at the first week where ATR is defined if
   c > final_lower, otherwise downtrend. Afterwards: if in uptrend and
   c_t < final_lower_{t-1}, switch to downtrend; if in downtrend and
   c_t > final_upper_{t-1}, switch to uptrend. Otherwise keep the state. Run
   the recursion over all weekly closes available in the window (~140 weeks).
6. Position: a market is long if its state is uptrend and flat (weight 0) if
   downtrend. No shorts.
7. Sizing: sigma_i = annualised standard deviation of the market's daily log
   returns over the last 60 sessions (x sqrt(252)). Raw weight_i =
   (0.10 / sigma_i) / 5 for each long market, capped at 0.5 per market. If
   total gross exceeds 1.5, scale all weights down proportionally. Uninvested
   capital stays in cash at 0%.
8. Expect each market to be flat roughly a quarter to a third of the time.

Implementation notes
* Weekly closes are the last available close of each calendar week
  (pandas "W" periods) in the window. The decision date's close is the last
  weekly close; on the engine's forced first decision (not a week-end) the
  latest close stands in for the current week's close.
* On the first week with a defined ATR, final_upper/final_lower are set to
  the basic bands. The recursion is rerun from the start of the window on
  every call (path-dependent, no state kept).
* Fewer than 36 weekly closes, missing prices, or a zero/undefined
  volatility gives that market weight 0.
* lookback = 700 sessions (about 140 weeks).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ATR_WEEKS = 35
MULT = 4.0
VOL_WINDOW = 60
RISK_SCALE = 0.10
N_MARKETS = 5
MAX_WEIGHT = 0.5
MAX_GROSS = 1.5


def _uptrend(c: np.ndarray) -> bool:
    """Run the close-only Supertrend over log weekly closes; True if uptrend at the end."""
    if len(c) < ATR_WEEKS + 1:
        return False
    absdiff = np.abs(np.diff(c))  # absdiff[k] = |c[k+1] - c[k]|
    start = ATR_WEEKS  # first week index with a defined ATR
    atr = float(absdiff[:ATR_WEEKS].mean())
    fl = c[start] - MULT * atr
    fu = c[start] + MULT * atr
    up = bool(c[start] > fl)
    for t in range(start + 1, len(c)):
        atr = ((ATR_WEEKS - 1) * atr + float(absdiff[t - 1])) / ATR_WEEKS
        basic_lower = c[t] - MULT * atr
        basic_upper = c[t] + MULT * atr
        new_fl = max(basic_lower, fl) if c[t - 1] > fl else basic_lower
        new_fu = min(basic_upper, fu) if c[t - 1] < fu else basic_upper
        if up and c[t] < fl:
            up = False
        elif (not up) and c[t] > fu:
            up = True
        fl, fu = new_fl, new_fu
    return up


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "6E=F", "ES=F"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in self.universe:
            if t not in prices.columns:
                continue
            px = prices[t]
            if px.isna().any() or (px <= 0).any():
                continue
            weekly = px.groupby(px.index.to_period("W")).last()
            c = np.log(weekly.to_numpy(dtype=float))
            if not _uptrend(c):
                continue
            logret = np.diff(np.log(px.to_numpy(dtype=float)))
            if len(logret) < VOL_WINDOW:
                continue
            sigma = float(np.std(logret[-VOL_WINDOW:], ddof=1)) * math.sqrt(252.0)
            if not math.isfinite(sigma) or sigma <= 0.0:
                continue
            out[t] = min((RISK_SCALE / sigma) / N_MARKETS, MAX_WEIGHT)
        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: w * scale for t, w in out.items()}
        return {t: float(w) for t, w in out.items()}
