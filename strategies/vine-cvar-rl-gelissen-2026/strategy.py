"""CRRA-CVaR long-short allocation across US equities, China equities and gold.

Paper: Gelissen, G. M. J. and Yuan, F. (2026), "Data-Driven Dynamic Portfolio
Selection with Vine Copula Simulation and Reinforcement Learning",
arXiv:2610.20037. https://arxiv.org/abs/2610.20037

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted daily closes of SPY,
   QQQ, DIA, ASHR, FXI, CNXT and GLD up to and including that day.
2. Take the most recent 564 daily log returns (565 closes) on which all seven
   ETFs have prices. If fewer are available, hold no position.
3. For each ETF, estimate an EWMA variance with decay 0.94:
   v(t+1) = 0.94 v(t) + 0.06 r(t)^2. Initialise v for the 61st return as the
   mean squared value of the first 60 returns. The standardised return
   z(t) = r(t) / sqrt(v(t)) is computed for returns 61 to 564 (504 values),
   each using only earlier returns in v(t).
4. Subtract from each ETF's z series its own mean over the 504 values. The
   current volatility forecast s is the square root of the variance updated with
   the latest return.
5. Each ETF's expected daily log return m is 0.5 times the mean of its latest
   504 daily log returns (shrunk halfway towards zero).
6. Build one-month scenarios from all 484 overlapping blocks of 21 consecutive
   rows of z, using the same rows for all ETFs so that their co-movement is
   kept. The scenario simple return of an ETF is
   exp(21 m + s * (sum of its z over the block)) - 1.
7. For weights w, the scenario gross portfolio return is X = 1 + sum(w_i R_i).
   The objective is the mean over scenarios of (1 - 1/X), which is CRRA utility
   with risk aversion 2, minus 0.05 times CVaR95. CVaR95 is the average of the
   25 largest scenario losses (loss = 1 - X), where 25 = ceil(0.05 * 484).
8. Constraints: the weights sum to 1, each weight lies between -0.20 and 0.60,
   and the sum of absolute weights is at most 1.5.
9. Maximise with a deterministic pairwise-exchange search. Start from equal
   weights of 1/7. For step size d = 0.10, evaluate every feasible move that
   adds d to one ETF and subtracts d from another, and apply the best one if it
   raises the objective by more than 1e-10. Repeat until no move improves it,
   then halve d. Continue through d = 0.05, 0.025, 0.0125, 0.00625 and stop
   after d = 0.003125.
10. Hold the resulting weights until the next month-end. The portfolio is always
    fully invested (net exposure 100%, gross between 100% and 150%) and is never
    out of the market; there is no cash position.

Implementation notes
* lookback = 600 sessions leaves a margin over the 565 closes needed, so that a
  few rows with a missing price can be dropped.
* "Hold no position" (rule 2) returns an empty target.
* An EWMA variance is floored at 1e-12.
* A candidate with any scenario X <= 0.01 is infeasible.
* Weight bounds and the gross limit are checked with a tolerance of 1e-9.
* Ties between moves go to the first pair in universe order (receiver, then
  giver). The search restarts from equal weights at every decision.
* The engine's one forced initial decision is not a month-end; it uses the data
  up to that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "QQQ", "DIA", "ASHR", "FXI", "CNXT", "GLD"]

N_RETURNS = 564
SEED_RETURNS = 60
DECAY = 0.94
VAR_FLOOR = 1e-12
MEAN_SHRINK = 0.5
BLOCK = 21
N_SCENARIOS = N_RETURNS - SEED_RETURNS - BLOCK + 1  # 484

CVAR_PENALTY = 0.05
TAIL_COUNT = math.ceil(0.05 * N_SCENARIOS)  # 25
MIN_GROSS_RETURN = 0.01

MIN_WEIGHT = -0.20
MAX_WEIGHT = 0.60
MAX_GROSS = 1.5
TOL = 1e-9
MIN_GAIN = 1e-10
STEPS = [0.10, 0.05, 0.025, 0.0125, 0.00625, 0.003125]


def scenario_returns(returns: np.ndarray) -> np.ndarray:
    """One-month scenario simple returns (scenarios x ETFs) from daily log returns."""
    variance = np.maximum((returns[:SEED_RETURNS] ** 2).mean(axis=0), VAR_FLOOR)
    standardised = []
    for row in returns[SEED_RETURNS:]:
        standardised.append(row / np.sqrt(variance))
        variance = np.maximum(DECAY * variance + (1.0 - DECAY) * row ** 2, VAR_FLOOR)
    z = np.array(standardised)
    z = z - z.mean(axis=0)
    vol = np.sqrt(variance)
    mean = MEAN_SHRINK * returns[SEED_RETURNS:].mean(axis=0)
    block_sums = np.array([z[k:k + BLOCK].sum(axis=0) for k in range(N_SCENARIOS)])
    return np.exp(BLOCK * mean + vol * block_sums) - 1.0


def objective(candidates: np.ndarray, scenarios: np.ndarray) -> np.ndarray:
    """CRRA utility minus the CVaR penalty for each row of ``candidates``."""
    gross = 1.0 + candidates @ scenarios.T
    feasible = (gross > MIN_GROSS_RETURN).all(axis=1)
    safe = np.where(gross > MIN_GROSS_RETURN, gross, 1.0)
    utility = (1.0 - 1.0 / safe).mean(axis=1)
    cvar = np.sort(1.0 - gross, axis=1)[:, -TAIL_COUNT:].mean(axis=1)
    return np.where(feasible, utility - CVAR_PENALTY * cvar, -np.inf)


def optimise(scenarios: np.ndarray) -> np.ndarray:
    """Deterministic pairwise-exchange search starting from equal weights."""
    n = scenarios.shape[1]
    identity = np.eye(n)
    # Row order (receiver, then giver) sets the tie-break: argmax takes the first.
    moves = np.array([identity[i] - identity[j] for i in range(n) for j in range(n) if i != j])
    weights = np.full(n, 1.0 / n)
    best = float(objective(weights[None, :], scenarios)[0])
    for step in STEPS:
        while True:
            candidates = weights + step * moves
            allowed = (
                (candidates >= MIN_WEIGHT - TOL).all(axis=1)
                & (candidates <= MAX_WEIGHT + TOL).all(axis=1)
                & (np.abs(candidates).sum(axis=1) <= MAX_GROSS + TOL)
            )
            if not allowed.any():
                break
            candidates = candidates[allowed]
            values = objective(candidates, scenarios)
            top = int(np.argmax(values))
            if not values[top] > best + MIN_GAIN:
                break
            weights = candidates[top]
            best = float(values[top])
    return weights


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "DIA", "ASHR", "FXI", "CNXT", "GLD"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKERS].dropna()
        if len(closes) < N_RETURNS + 1:
            return {}
        levels = closes.iloc[-(N_RETURNS + 1):].to_numpy(dtype=float)
        returns = np.diff(np.log(levels), axis=0)
        solution = optimise(scenario_returns(returns))
        return {ticker: float(w) for ticker, w in zip(TICKERS, solution)}
