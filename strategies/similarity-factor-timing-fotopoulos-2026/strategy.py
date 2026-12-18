"""Factor timing by economic-state similarity with a significance filter.

Paper: Fotopoulos, A. (2026), "Factor Timing Portfolio Construction Based On
Economic Similarity", SSRN working paper. doi:10.2139/ssrn.7798779

Rules (meta.json "rules"):
1. Factor spreads: for each factor ETF F in {MTUM, QUAL, USMV, VLUE, IWM}, the
   spread is the daily return of F minus the daily return of SPY.
2. State vector on each day t (all computed from closes): (a) the ^VIX level;
   (b) the 63-session change in ^TNX; (c) the 63-session log change of the
   HYG/LQD price ratio; (d) the 63-session SPY return. Standardise each variable
   using its mean and standard deviation over the available window.
3. At each month-end decision date T, take the available history of at most 700
   sessions. The candidate dates are all dates s such that s+21 sessions is at
   or before T (no overlap with the future). For each, the target is the
   cumulative spread return over the next 21 sessions.
4. Compute the Euclidean distance between the state at T and the state at each
   candidate date. For each factor, select the most similar 20% of candidate
   dates (fixed percentile). The predicted return is the mean forward
   21-session spread return over these dates.
5. Significance test: compute a t-statistic of that mean, using an effective
   sample of the selected dates divided by 21 to account for overlapping
   windows. If |t| < 1.5 the position is zero; otherwise the sign of the mean
   sets long (+1) or short (-1) of the spread.
6. Weights: for each factor with sign s, add +0.2*s to the factor ETF and
   -0.2*s to SPY. Sum the SPY weights across factors. Maximum gross is 2.0.
   Unused capital stays in cash. Weights on ^VIX and ^TNX are always 0.
7. Hold until the next month-end. Rebalance monthly.

Implementation notes
* lookback = 700 sessions; the window passed in is the "available history".
* The "cumulative spread return" over the next 21 sessions of candidate s is
  read as the sum of the 21 daily spreads on sessions s+1 .. s+21 (simplest
  reading of cumulating a daily return difference).
* Standardisation uses the mean and sample standard deviation (ddof=1) of each
  state variable over all rows of the window where it is defined (the first 63
  rows lack the 63-session variables). Candidates and T need all four values.
* The 20% selection is floor(0.2 * number of candidates) dates (at least 1),
  nearest first; ties in distance go to the earlier date (stable sort).
  Distances do not depend on the factor, so all factors use the same dates.
* t = mean / (std / sqrt(max(2, n/21))) with std the sample std (ddof=1) of the
  selected targets and n the number selected. A zero or undefined std gives a
  zero position.
* Fewer than 30 candidate dates, a missing state at T, or a degenerate
  (zero/undefined) standard deviation of a state variable: hold nothing.
* HYG, LQD, ^VIX and ^TNX are state variables only and always get weight 0.
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FACTORS = ["MTUM", "QUAL", "USMV", "VLUE", "IWM"]
MARKET = "SPY"
STATE_ONLY = ["HYG", "LQD", "^VIX", "^TNX"]
STATE_WINDOW = 63
HORIZON = 21
SIMILAR_FRACTION = 0.20
T_THRESHOLD = 1.5
MIN_CANDIDATES = 30
SLICE = 0.2


class Strategy(BaseStrategy):
    universe = ["SPY", "MTUM", "QUAL", "USMV", "VLUE", "IWM", "HYG", "LQD", "^VIX", "^TNX"]
    rebalance = "M"
    lookback = 700

    def _flat(self) -> dict[str, float]:
        return {t: 0.0 for t in self.universe}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = self._flat()
        n_rows = len(prices)
        if n_rows <= STATE_WINDOW + HORIZON:
            return out

        # State variables (rule 2).
        state = pd.DataFrame(
            {
                "vix": prices["^VIX"],
                "tnx": prices["^TNX"].diff(STATE_WINDOW),
                "credit": np.log(prices["HYG"] / prices["LQD"]).diff(STATE_WINDOW),
                "mkt": prices[MARKET] / prices[MARKET].shift(STATE_WINDOW) - 1.0,
            }
        ).replace([np.inf, -np.inf], np.nan)
        mean = state.mean()
        std = state.std(ddof=1)
        if not bool((std > 0).all()) or bool(std.isna().any()):
            return out
        z = (state - mean) / std

        z_now = z.iloc[-1]
        if bool(z_now.isna().any()):
            return out

        # Forward 21-session spread targets (rule 3): sum of daily spreads s+1..s+21.
        rets = prices[FACTORS + [MARKET]].pct_change()
        spreads = rets[FACTORS].sub(rets[MARKET], axis=0)
        targets = spreads.rolling(HORIZON).sum().shift(-HORIZON)

        positions = np.arange(n_rows)
        valid = (positions + HORIZON <= n_rows - 1) & z.notna().all(axis=1).to_numpy()
        valid &= targets.notna().all(axis=1).to_numpy()
        cand = positions[valid]
        if len(cand) < MIN_CANDIDATES:
            return out

        # Distance and similarity selection (rule 4).
        diff = z.to_numpy()[cand] - z_now.to_numpy()[None, :]
        dist = np.sqrt((diff ** 2).sum(axis=1))
        k = max(1, int(np.floor(SIMILAR_FRACTION * len(cand))))
        order = np.argsort(dist, kind="stable")[:k]
        chosen = cand[order]

        spy_weight = 0.0
        eff_n = max(2.0, k / HORIZON)
        for f in FACTORS:
            sel = targets[f].to_numpy()[chosen]
            sel = sel[np.isfinite(sel)]
            if len(sel) < 2:
                continue
            m = float(sel.mean())
            s = float(sel.std(ddof=1))
            if not np.isfinite(s) or s <= 0.0:
                continue
            t_stat = m / (s / np.sqrt(eff_n))
            if not np.isfinite(t_stat) or abs(t_stat) < T_THRESHOLD:
                continue
            sign = 1.0 if m > 0 else -1.0
            out[f] = float(SLICE * sign)
            spy_weight -= SLICE * sign

        out[MARKET] = float(spy_weight)
        return out
