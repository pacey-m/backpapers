"""Principal Portfolios: momentum cross-predictability across US size and value.

Paper: Kelly, B., Malamud, S. and Pedersen, L. H. (2023), "Principal Portfolios",
The Journal of Finance 78(1), 347-387. doi:10.1111/jofi.13199

Rules (meta.json "rules"):
1. Universe: the nine ETFs IVE, IVV, IVW, IJJ, IJH, IJK, IJS, IJR and IJT
   (N = 9), standing in for the paper's size and value portfolios. Use daily
   adjusted closes P.
2. Decide at the last session t of each month. Hold the weights until the next
   month-end.
3. Signal at any session d: each ETF's cumulative return over the past 20
   sessions, P[d]/P[d-20] - 1. Rank the nine values cross-sectionally (ascending,
   so the highest return gets rank 9; ties get the average rank), divide each
   rank by 9, then subtract the cross-sectional mean. This gives the vector S[d].
4. Return to be predicted over a 20-session block ending at session e: each
   ETF's P[e]/P[e-20] - 1, minus the equal-weighted average of the nine returns
   over the same block. This gives the vector R.
5. Training sample: non-overlapping 20-session blocks counted backwards from t.
   For k = 0, 1, ..., K-1, pair R for the block ending at t-20k with S at session
   t-20k-20. K is the largest number of complete pairs that fits in the
   available price history, capped at 120. If K is below 12, hold nothing.
6. Prediction matrix: Pi = (1/K) x sum over the K pairs of the outer product
   R x S'.
7. Compute the singular value decomposition Pi = U x diag(singular values) x V',
   with singular values in descending order. Principal portfolio k (k = 1, 2, 3)
   holds the weight vector u_k x (v_k' S[t]).
8. Target weights are the equal-weighted average of the three leading principal
   portfolios: w = (1/3) x sum over k = 1..3 of u_k x (v_k' S[t]). No rescaling
   or volatility targeting. w is dollar-neutral by construction (its mean is
   subtracted only to remove rounding error). Uninvested capital stays in cash.
9. Trades execute at the next session's close (handled by the engine).

Implementation notes
* Offsets are positional rows of the price window, with t as the last row. Only
  rows where all nine prices exist are used.
* A pair k needs the rows t-20k (block end), t-20k-20 (block start and signal
  date) and t-20k-40 (signal lookback).
* lookback = 700 sessions, which gives K = 33 with a full window.
* The product u_k (v_k' S) does not depend on the SVD sign convention.
* The engine's forced initial decision is not a month-end; it is treated like
  any other decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["IVE", "IVV", "IVW", "IJJ", "IJH", "IJK", "IJS", "IJR", "IJT"]
HORIZON = 20
MAX_PAIRS = 120
MIN_PAIRS = 12
N_COMPONENTS = 3


def _signals(values: np.ndarray, rows: np.ndarray) -> np.ndarray:
    """Demeaned cross-sectional momentum ranks, one row per session in ``rows``."""
    momentum = values[rows] / values[rows - HORIZON] - 1.0
    ranks = pd.DataFrame(momentum).rank(axis=1, method="average").to_numpy()
    scaled = ranks / values.shape[1]
    return scaled - scaled.mean(axis=1, keepdims=True)


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        values = prices[TICKERS].dropna().to_numpy(dtype=float)
        last = len(values) - 1

        # Pair k needs row last - 20k - 40 to exist.
        n_pairs = min(MAX_PAIRS, max(0, (last - 2 * HORIZON) // HORIZON + 1))
        if n_pairs < MIN_PAIRS:
            return {ticker: 0.0 for ticker in TICKERS}

        block_ends = last - HORIZON * np.arange(n_pairs)
        signal_rows = block_ends - HORIZON

        block_returns = values[block_ends] / values[signal_rows] - 1.0
        relative = block_returns - block_returns.mean(axis=1, keepdims=True)
        train_signals = _signals(values, signal_rows)

        # Element (i, j): how asset j's signal predicted asset i's relative return.
        prediction = relative.T @ train_signals / n_pairs
        left, _, right_t = np.linalg.svd(prediction)

        current = _signals(values, np.array([last]))[0]
        exposures = right_t[:N_COMPONENTS] @ current
        target = left[:, :N_COMPONENTS] @ exposures / N_COMPONENTS
        target = target - target.mean()

        return {ticker: float(weight) for ticker, weight in zip(TICKERS, target)}
