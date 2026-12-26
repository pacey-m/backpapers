"""Liquidity-adjusted CVaR portfolio of Bitcoin, stocks and Treasuries.

Paper: Bibi, F., Malik, M. U., Ajmal, M. M. and Khan, N. (2026), "On-Chain
Contagion Intelligence for Hybrid Portfolio Construction: A Temporal
Heterogeneous Graph Transformer with Decision-Focused, Liquidity-Adjusted CVaR
Optimization across Tokenized and Traditional Assets", Journal of Innovative
Research in Management Sciences 7(4). doi:10.62270/jimrs.v7i4.16

Rules (meta.json "rules"):
1. Universe: GBTC, SPY and IEF. Decide at the last session of each month using
   adjusted daily closes up to and including that day.
2. Take the last 525 closes of the three instruments, using only days on which
   all three have a price. For each of the last 504 days in that window compute
   each instrument's overlapping 21-session simple return, P(t)/P(t-21) - 1.
   These 504 joint observations are the scenarios. Hold nothing until 525 closes
   are available.
3. The candidate portfolios are all weight vectors on a 5% grid with GBTC from
   0% to 20%, SPY from 0% to 100%, IEF from 0% to 100% and a total of at most
   100%. There is no shorting and no leverage.
4. For each candidate, the scenario returns are the weighted sum of the
   instruments' scenario returns (the uninvested part returns zero). Its
   expected return is the mean over all 504 scenarios.
5. Its 95% CVaR is minus the average of the 26 lowest scenario returns (5% of
   504, rounded up).
6. Its liquidation cost is the weighted sum of fixed one-way selling costs: 1.0%
   for GBTC, 0.05% for SPY and 0.10% for IEF, meant to represent selling under
   stress. The liquidity-adjusted CVaR is the CVaR plus this cost.
7. Keep the candidates whose liquidity-adjusted CVaR is at most 5% (on the
   21-session horizon). The all-cash candidate is always allowed.
8. Choose the allowed candidate with the highest expected return. Break ties by
   the lower liquidity-adjusted CVaR. If no allowed candidate has a positive
   expected return, hold all cash.
9. Set the chosen weights as target weights until the next month-end. The rest of
   the capital stays in cash.

Implementation notes
* The grid is built in integer units of 5%, so the 100% total is checked exactly.
* A tolerance of 1e-12 applies to the 5% limit, to ties and to the test for a
  positive expected return.
* Candidates still tied after both criteria are resolved by grid order (the
  lowest GBTC, then SPY, then IEF weight), which the rules leave open.
* lookback is slightly above 525 so that a few days with a missing price can be
  dropped and 525 joint closes still remain.
* The engine's one forced initial decision is not a month-end; it applies the
  same calculation to the closes available on that day.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["GBTC", "SPY", "IEF"]
CLOSES = 525
HORIZON = 21
SCENARIOS = CLOSES - HORIZON                   # 504
TAIL_COUNT = math.ceil(0.05 * SCENARIOS)       # 26
GRID_UNITS = 20                                # 100% in steps of 5%
MAX_UNITS = [4, 20, 20]                        # GBTC 20%, SPY 100%, IEF 100%
SELL_COSTS = [0.01, 0.0005, 0.001]             # same order as ASSETS
RISK_LIMIT = 0.05
TOL = 1e-12


def candidate_weights() -> np.ndarray:
    """All long-only grid portfolios, one row each, columns in ASSETS order."""
    units = [
        (g, s, i)
        for g in range(MAX_UNITS[0] + 1)
        for s in range(MAX_UNITS[1] + 1)
        for i in range(MAX_UNITS[2] + 1)
        if g + s + i <= GRID_UNITS
    ]
    return np.array(units, dtype=float) / GRID_UNITS


class Strategy(BaseStrategy):
    universe = ["GBTC", "SPY", "IEF"]
    rebalance = "M"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in ASSETS}
        joint = prices[ASSETS].dropna()
        if len(joint) < CLOSES:
            return cash

        window = joint.iloc[-CLOSES:].to_numpy(dtype=float)
        scenarios = window[HORIZON:] / window[:-HORIZON] - 1.0

        grid = candidate_weights()
        returns = scenarios @ grid.T           # (scenarios, candidates)
        expected = returns.mean(axis=0)
        cvar = -np.sort(returns, axis=0)[:TAIL_COUNT].mean(axis=0)
        adjusted = cvar + grid @ np.array(SELL_COSTS)

        all_cash = grid.sum(axis=1) == 0.0
        allowed = (adjusted <= RISK_LIMIT + TOL) | all_cash

        best_return = expected[allowed].max()
        if not best_return > TOL:
            return cash

        tied = np.flatnonzero(allowed & (expected >= best_return - TOL))
        lowest_risk = adjusted[tied].min()
        chosen = tied[adjusted[tied] <= lowest_risk + TOL][0]
        return {t: float(grid[chosen, k]) for k, t in enumerate(ASSETS)}
