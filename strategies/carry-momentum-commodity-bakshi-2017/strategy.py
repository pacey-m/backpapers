"""Commodity carry long-short (five most backwardated vs five most contangoed).

Paper: Bakshi, G., Gao, X. and Rossi, A. G. P. (2017), "Understanding the Sources
of Risk Underlying the Cross Section of Commodity Returns", Management Science.
doi:10.1287/mnsc.2017.2840

Rules (meta.json "rules"):
1. Universe: the 21 commodity futures listed in the instruments. On the last
   session of each month, a market is eligible if it has a roll yield (front
   contract against the next contract) on that date.
2. Signal: classify each eligible market by the slope of its futures curve between
   the front and next contract. A positive roll yield means backwardation (the
   paper's ln(next price / front price) below zero) and a negative one means
   contango. The roll yield used is the engine's annualised one.
3. Long leg: among the backwardated markets only, buy the five with the most
   positive roll yield (the most backwardated). If fewer than five are
   backwardated, buy all that are (our choice).
4. Short leg: among the contangoed markets only, sell short the five with the most
   negative roll yield (the steepest contango). If fewer than five are in
   contango, short all that are (our choice).
5. Weights: each leg is equally weighted and totals 100% of NAV in notional, so
   with five names per side each long is +20% and each short is -20% (gross 200%,
   net zero). A leg with fewer names still totals 100%, split equally among them;
   a leg with no names is left empty (our choice). All other markets get zero
   weight.
6. Rebalance monthly: form the portfolio from the month-end signal and hold it
   until the next month-end, with no other filter, stop or volatility scaling.

Implementation notes
* The roll yield is ctx.carry[ticker]. A market with a missing or non-finite value
  is not eligible. A roll yield of exactly zero belongs to neither side.
* Ties are broken by instrument order (Python's sort is stable).
* The signal needs no price history, so lookback is only a few sessions.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied to the roll yields known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

NAMES_PER_LEG = 5
LEG_NOTIONAL = 1.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "HO=F", "NG=F", "RB=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        roll_yield = {
            t: float(ctx.carry[t])
            for t in self.universe
            if t in ctx.carry and math.isfinite(ctx.carry[t])
        }
        backwardated = [t for t, y in roll_yield.items() if y > 0.0]
        contangoed = [t for t, y in roll_yield.items() if y < 0.0]

        longs = sorted(backwardated, key=lambda t: -roll_yield[t])[:NAMES_PER_LEG]
        shorts = sorted(contangoed, key=lambda t: roll_yield[t])[:NAMES_PER_LEG]

        target = {t: 0.0 for t in self.universe}
        for t in longs:
            target[t] = LEG_NOTIONAL / len(longs)
        for t in shorts:
            target[t] = -LEG_NOTIONAL / len(shorts)
        return target
