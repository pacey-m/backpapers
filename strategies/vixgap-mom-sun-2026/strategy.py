"""Risk-managed stock momentum with a VIX volatility-gap cut.

Paper: 孫浩陽 (2026), "Predicting Momentum Crashes: Option-Implied Risk, Market
States, and Explainable Machine Learning for Dynamic Risk Management", Advances
in Economics and Management Research 18, 886-897.
doi:10.56028/aemr.18.1.886-897.2026

Rules (meta.json "rules"):
1. Decide on the last session of each month. The traded instruments are the
   S&P 500 members on that date; ^VIX and ^GSPC are signals only and always
   have weight 0.
2. For each member stock, take its month-end closes (last available close in
   each calendar month). The momentum score is the close at the previous
   month-end divided by the close 12 month-ends before the current one, minus 1.
   This is the 11-month return that skips the latest month (12-1 momentum).
3. A stock is eligible if it has a score and daily returns for each of the last
   21 sessions. With N eligible stocks, let n = floor(N/3). The n highest scores
   are the long leg and the n lowest are the short leg. If n is 0, hold nothing.
4. Build the unit portfolio: each long stock has weight +1/n and each short
   stock -1/n (100% long and 100% short). All other stocks have weight 0.
5. Momentum volatility: apply these current unit weights to the daily simple
   returns of the last 21 sessions, then take the sample standard deviation of
   the 21 portfolio returns times the square root of 252.
6. Volatility-target scale: s = min(1.0, 0.10 / momentum volatility), a 10%
   annual target. The cap of 1.0 keeps gross exposure at or below 200% of NAV.
7. Volatility gap on each session: the VIX close minus 100 times the annualised
   (square root of 252) sample standard deviation of the last 21 daily simple
   returns of ^GSPC, in volatility points.
8. The gap is unusually high if its value on the decision date is strictly above
   the 80th percentile of the daily gap values of the previous sessions (up to
   504 sessions before the decision date, excluding that date; at least 252 are
   required). If so, multiply s by 0.5. If fewer than 252 values exist, make no
   cut.
9. Target weights are s times the unit weights. They are held until the next
   month-end; the rest of the capital stays in cash. The cut is expected to
   apply in roughly one month in five.

Implementation notes
* lookback = 500 sessions, about the most the index price history (from 2016)
  allows. It holds at most 478 earlier gap values, so the "up to 504" window of
  rule 8 is truncated to 478 (still well above the required 252).
* The current month-end close is the last row of the window, so the score is
  P(m-1) / P(m-12) - 1. (The engine's forced initial decision is not a month-end;
  there the latest close stands in for it.)
* Missing prices are not forward-filled: a stock needs both score month-end
  closes and the 22 closes behind its 21 daily returns.
* Ties in the ranking are broken by ticker order.
* The gap is computed on sessions where both ^VIX and ^GSPC give a value. If the
  decision date has none, the latest available gap is used and is left out of
  its own percentile history.
* The percentile uses linear interpolation (the numpy default).
* If momentum volatility is zero or not finite, hold nothing.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

INDEX_NAME = "SP500"
VIX = "^VIX"
MARKET = "^GSPC"

FAR_MONTHS = 12
SKIP_MONTHS = 1
LEG_DIVISOR = 3
VOL_WINDOW = 21
ANNUALISE = 252
TARGET_VOL = 0.10
MAX_SCALE = 1.0
GAP_HISTORY = 504
GAP_MIN_HISTORY = 252
GAP_PERCENTILE = 80.0
GAP_CUT = 0.5


class Strategy(BaseStrategy):
    universe = [INDEX_NAME, VIX, MARKET]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = sorted(c for c in prices.columns if c not in (VIX, MARKET))
        closes = prices[stocks]

        month_end = closes.groupby(closes.index.to_period("M")).last()
        if len(month_end) <= FAR_MONTHS or len(closes) <= VOL_WINDOW:
            return {}
        score = month_end.iloc[-1 - SKIP_MONTHS] / month_end.iloc[-1 - FAR_MONTHS] - 1.0

        recent = closes.iloc[-(VOL_WINDOW + 1):]
        complete = recent.notna().all()
        eligible = score[complete & np.isfinite(score)]
        n = len(eligible) // LEG_DIVISOR
        if n == 0:
            return {}

        ranked = eligible.sort_index().sort_values(ascending=False, kind="stable")
        longs = list(ranked.index[:n])
        shorts = list(ranked.index[-n:])

        daily = recent[longs + shorts].pct_change().iloc[1:]
        unit_returns = daily[longs].sum(axis=1) / n - daily[shorts].sum(axis=1) / n
        mom_vol = float(unit_returns.std(ddof=1)) * math.sqrt(ANNUALISE)
        if not math.isfinite(mom_vol) or mom_vol <= 0.0:
            return {}

        scale = min(MAX_SCALE, TARGET_VOL / mom_vol)
        if self._gap_is_high(prices):
            scale *= GAP_CUT

        weight = float(scale / n)
        target = {ticker: weight for ticker in longs}
        target.update({ticker: -weight for ticker in shorts})
        return target

    def _gap_is_high(self, prices: pd.DataFrame) -> bool:
        market_returns = prices[MARKET].dropna().pct_change()
        realised = 100.0 * market_returns.rolling(VOL_WINDOW).std(ddof=1) * math.sqrt(ANNUALISE)
        gap = (prices[VIX] - realised).dropna()
        history = gap.iloc[:-1].iloc[-GAP_HISTORY:]
        if len(history) < GAP_MIN_HISTORY:
            return False
        threshold = float(np.percentile(history.to_numpy(), GAP_PERCENTILE))
        return float(gap.iloc[-1]) > threshold
