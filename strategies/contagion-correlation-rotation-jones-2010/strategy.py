"""Contagion correlation-spike rotation from equities to Treasuries.

Paper: Jones, F. J. (2010), "Lessons on Investment Management from the Global
Recession and Bear Market", SSRN Electronic Journal (SSRN 1568894).
The paper is a review; the trading rule below is our own interpretation.

Rules (meta.json "rules"):
1. Universe: risk assets SPY, EFA, EEM, VNQ (signal and SPY traded); safe
   assets TLT and IEF.
2. At each weekly decision (last session of the week), compute daily returns
   of SPY, EFA, EEM and VNQ over the last 60 sessions and the average of the
   6 pairwise correlations (avg_corr).
3. Compute avg_corr at each of the previous 250 weekly-or-daily decision
   points (use daily rolling values over the last 250 sessions) and take its
   80th percentile as the threshold.
4. Contagion alarm = avg_corr is above its 80th percentile threshold AND SPY
   close is below its 200-session simple moving average.
5. Once the alarm is on, it stays on until avg_corr falls below its trailing
   250-session median OR SPY closes above its 200-session SMA.
6. If no alarm: hold 100% SPY. If alarm: hold 50% TLT and 50% IEF, with no
   equity.
7. Expected to be out of equities roughly 10-20% of the time. No leverage, no
   shorts, cash earns nothing.

Implementation notes
* avg_corr is a daily series: the mean of the six 60-session rolling
  correlations of daily returns. The threshold (80th percentile) and the
  median are taken over the last 250 daily values of avg_corr, including the
  current one (simplest reading of "trailing 250 sessions").
* The alarm is path dependent, so it is rebuilt on every call (no state kept
  on self): starting from "off" at the first weekly decision where all inputs
  are available, the entry/exit rules are applied at each week's last session
  in the window, ending at the decision date. With lookback = 600, about 290
  sessions (~58 weekly decisions) are used for this replay; since the exit
  conditions trigger often, the state does not depend on the arbitrary start.
* The current decision date always counts as a decision point (the engine's
  forced first decision is not a week end).
* While the alarm stays on, the 50/50 TLT/IEF split is rebalanced weekly.
* If inputs are missing on the decision date, the alarm is treated as off.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RISK = ["SPY", "EFA", "EEM", "VNQ"]
CORR_WINDOW = 60
PCT_WINDOW = 250
PCT_LEVEL = 0.80
SMA_WINDOW = 200
SAFE_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "VNQ", "TLT", "IEF"]
    rebalance = "W"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices[RISK].pct_change()
        pairs = [(a, b) for i, a in enumerate(RISK) for b in RISK[i + 1:]]
        corrs = [rets[a].rolling(CORR_WINDOW).corr(rets[b]) for a, b in pairs]
        avg_corr = pd.concat(corrs, axis=1).mean(axis=1, skipna=False)
        threshold = avg_corr.rolling(PCT_WINDOW).quantile(PCT_LEVEL)
        median = avg_corr.rolling(PCT_WINDOW).median()
        spy = prices["SPY"]
        sma = spy.rolling(SMA_WINDOW).mean()

        # Weekly decision points: last session of each week in the window,
        # plus the decision date itself.
        weeks = prices.index.to_period("W")
        n = len(prices)
        points = [i for i in range(n) if i == n - 1 or weeks[i] != weeks[i + 1]]

        alarm = False
        for i in points:
            c, thr, med = avg_corr.iloc[i], threshold.iloc[i], median.iloc[i]
            px, ma = spy.iloc[i], sma.iloc[i]
            values = (c, thr, med, px, ma)
            if not all(math.isfinite(float(v)) for v in values):
                alarm = False
                continue
            if alarm:
                if c < med or px > ma:
                    alarm = False
            else:
                alarm = bool(c > thr and px < ma)

        if alarm:
            return {"TLT": SAFE_WEIGHT, "IEF": SAFE_WEIGHT, "SPY": 0.0}
        return {"SPY": 1.0, "TLT": 0.0, "IEF": 0.0}
