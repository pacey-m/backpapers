"""Cross-asset futures momentum and carry premia.

Paper: Scott, L. O. and Cavaglia, S. M. F. G. (2017), "A Wealth Management
Perspective on Factor Premia and the Value of Downside Protection", The Journal
of Portfolio Management 43(3). doi:10.3905/jpm.2017.43.3.033

Rules (meta.json "rules"):
1. Seven groups: equity (ES, NQ, RTY, YM), Treasuries (ZT, ZF, ZN, ZB, UB),
   energy (CL, BZ, NG, RB, HO), metals (GC, SI, HG, PL, PA), grains (ZC, ZS, ZW,
   KE, ZM, ZL), livestock (LE, HE, GF) and currencies (6E, 6J, 6B, 6A, 6C, 6S,
   6M, 6N), all as front-contract '=F' series.
2. Decide on the last session of each month. Month-end prices are the adjusted
   close on the last session of each month.
3. Momentum signal: the latest month-end close divided by the close 12
   month-ends earlier, minus 1 (no month skipped). A future is eligible only if
   both closes exist.
4. Carry signal: the future's annualised roll yield on the decision date
   (positive means backwardation). A future is eligible for carry only if this
   value is available and it has at least 253 daily closes up to the decision
   date.
5. For each group and each signal separately, rank the n eligible futures from
   lowest (rank 1) to highest (rank n), giving tied values their average rank.
   The raw weight is rank minus (n+1)/2, rescaled so that the positive weights
   sum to +1 and the negative weights to -1. If n is below 2 or all signals are
   tied, that sleeve holds nothing.
6. Volatility scaling: for each sleeve, apply its current raw weights to the
   last 252 daily returns of its futures, take the standard deviation of the
   resulting series and multiply by the square root of 252. Multiply the raw
   weights by 10% divided by this volatility, with the multiplier capped at 3.
7. Combine the 14 sleeves (7 groups times 2 signals) with a fixed weight of 1/14
   each. An empty sleeve's share is left unused and is not redistributed.
8. Sum the positions future by future. If the sum of absolute weights exceeds 2,
   scale all weights down proportionally so that it equals 2. Do not scale up.
9. Hold the weights until the next month-end. There is no equity core position:
   only the long-short premia are traded.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window; the current month's entry is the decision date's close. (The engine's
  one forced initial decision is not a month-end; there the latest close stands
  in for it.)
* Daily returns are not forward-filled across gaps; a missing return counts as 0
  in the sleeve volatility. The standard deviation is the sample one.
* A sleeve whose volatility is zero or not finite is left empty.
* lookback = 280 sessions covers the 13 month-ends and the 253 daily closes.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GROUPS = (
    ("ES=F", "NQ=F", "RTY=F", "YM=F"),
    ("ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F"),
    ("CL=F", "BZ=F", "NG=F", "RB=F", "HO=F"),
    ("GC=F", "SI=F", "HG=F", "PL=F", "PA=F"),
    ("ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F"),
    ("LE=F", "HE=F", "GF=F"),
    ("6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F"),
)
MOMENTUM_MONTHS = 12
CARRY_MIN_CLOSES = 253
VOL_WINDOW = 252
SLEEVE_VOL = 0.10
MAX_MULTIPLIER = 3.0
SLEEVES = 14
MAX_GROSS = 2.0


def _rank_weights(signal: pd.Series) -> pd.Series | None:
    """Demeaned rank weights with +1 long and -1 short, or None if empty."""
    n = len(signal)
    if n < 2:
        return None
    raw = signal.rank(method="average") - (n + 1) / 2.0
    positive = float(raw[raw > 0.0].sum())
    if positive <= 0.0:
        return None
    return raw / positive


class Strategy(BaseStrategy):
    universe = [ticker for group in GROUPS for ticker in group]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe]

        month_end = closes.groupby(closes.index.to_period("M")).last()
        if len(month_end) > MOMENTUM_MONTHS:
            momentum = month_end.iloc[-1] / month_end.iloc[-1 - MOMENTUM_MONTHS] - 1.0
        else:
            momentum = pd.Series(np.nan, index=self.universe)
        momentum = momentum.replace([np.inf, -np.inf], np.nan)

        roll_yield = pd.Series(
            {t: ctx.carry.get(t, np.nan) for t in self.universe}, dtype=float
        )
        carry = roll_yield.where(closes.count() >= CARRY_MIN_CLOSES)
        carry = carry.replace([np.inf, -np.inf], np.nan)

        returns = closes.pct_change(fill_method=None).iloc[-VOL_WINDOW:].fillna(0.0)
        total = pd.Series(0.0, index=self.universe)

        for group in GROUPS:
            for signal in (momentum, carry):
                raw = _rank_weights(signal[list(group)].dropna())
                if raw is None:
                    continue
                sleeve = returns[list(raw.index)].mul(raw, axis=1).sum(axis=1)
                vol = float(sleeve.std()) * math.sqrt(252.0)
                if not math.isfinite(vol) or vol <= 0.0:
                    continue
                multiplier = min(SLEEVE_VOL / vol, MAX_MULTIPLIER)
                total = total.add(raw * multiplier / SLEEVES, fill_value=0.0)

        gross = float(total.abs().sum())
        if gross > MAX_GROSS:
            total = total * (MAX_GROSS / gross)

        return {t: float(total[t]) for t in self.universe}
