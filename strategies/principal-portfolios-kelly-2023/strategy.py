"""Principal portfolios: momentum cross-predictability across futures.

Paper: Kelly, B., Malamud, S. and Pedersen, L. H. (2023), "Principal
Portfolios", The Journal of Finance 78(1), 347-387. doi:10.1111/jofi.13199

Rules (meta.json "rules"):
1. Universe: the 39 front-month futures listed in instruments. At each
   decision, use only the markets that have prices over the whole estimation
   window below; N is their number.
2. Decide at the last session of each month. The trade is filled at the next
   session's close. Hold until the next monthly rebalance.
3. Signal at any formation date s: each market's cumulative return over the 20
   sessions ending at s. Rank these returns across the N markets (1 = lowest,
   average ranks for ties), divide each rank by N and subtract the
   cross-sectional mean of the results. This gives the vector S_s.
4. Return following a formation date s: each market's cumulative return over
   the 20 sessions after s, divided by its volatility at s (standard deviation
   of daily returns over the 60 sessions ending at s, times sqrt(252)). Then
   subtract the equal-weighted mean of these scaled returns across the N
   markets. This gives the vector R_s.
5. Training sample: 30 non-overlapping 20-session periods, counted backwards
   from the decision date t, so the formation dates are s = t-20, t-40, ...,
   t-600 sessions. The last return window ends at t.
6. Prediction matrix: Pi = (1/30) * sum over the 30 formation dates of
   R_s S_s'. Take its singular value decomposition Pi = U diag(l) V', with
   singular values in decreasing order.
7. Principal portfolios: compute today's signal S_t as above. For k = 1, 2, 3
   the k-th principal portfolio holds the vector u_k times the scalar
   (S_t . v_k). Average the three with equal weights:
   q = (1/3) * sum of (S_t . v_k) u_k. Then subtract the mean of q across
   markets.
8. Futures weights: w_i = 0.10 * q_i / vol_i, where vol_i is the market's
   annualised 60-session volatility at t. If the sum of absolute weights
   exceeds 2, scale all weights down proportionally so that it equals 2. Do not
   otherwise normalise. Markets not used get weight 0.

Implementation notes
* The estimation window is the last 661 sessions (600 back to the oldest
  formation date, plus 60 daily returns before it).
* Isolated price gaps of up to 5 sessions are forward-filled. A market is then
  eligible only if all 661 prices are positive and its volatility is above zero
  at every formation date and at t. lookback has 5 extra rows so that a gap at
  the start of the window can also be filled.
* With fewer than 661 rows or fewer than 10 eligible markets, all weights are 0.
* Signal ranks use raw (not volatility-scaled) 20-session returns.
* The product u_k v_k' does not depend on the SVD sign convention.
* The skip day between data and holding period comes from the engine filling at
  the next session's close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PERIOD = 20
N_PERIODS = 30
VOL_WINDOW = 60
ANNUALISATION = 252
N_PORTFOLIOS = 3
MULTIPLIER = 0.10
MAX_GROSS = 2.0
MIN_MARKETS = 10
MAX_GAP = 5
WINDOW = PERIOD * N_PERIODS + VOL_WINDOW + 1  # 661 prices


def _rank_signal(returns: np.ndarray) -> np.ndarray:
    """Demeaned rank / N across markets (columns), one row per date."""
    scaled = pd.DataFrame(returns).rank(axis=1, method="average").to_numpy() / returns.shape[1]
    return scaled - scaled.mean(axis=1, keepdims=True)


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = WINDOW + MAX_GAP

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}
        if len(prices) < WINDOW:
            return flat

        window = prices.reindex(columns=self.universe).ffill(limit=MAX_GAP).iloc[-WINDOW:]
        priced = window.loc[:, (window > 0.0).all()]
        daily = priced.pct_change()

        t = WINDOW - 1
        formation = [t - PERIOD * j for j in range(1, N_PERIODS + 1)]
        dates = formation + [t]

        # Annualised volatility at each formation date and at t (last row).
        vol = np.array(
            [daily.iloc[s - VOL_WINDOW + 1 : s + 1].std().to_numpy() for s in dates]
        ) * math.sqrt(ANNUALISATION)

        eligible = (vol > 0.0).all(axis=0)
        names = list(priced.columns[eligible])
        if len(names) < MIN_MARKETS:
            return flat

        values = priced[names].to_numpy(dtype=float)
        vol = vol[:, eligible]

        # Signals at the formation dates and at t.
        past = np.array([values[s] / values[s - PERIOD] - 1.0 for s in dates])
        signals = _rank_signal(past)

        # Volatility-scaled, demeaned returns following each formation date.
        following = np.array([values[s + PERIOD] / values[s] - 1.0 for s in formation])
        scaled = following / vol[:-1]
        relative = scaled - scaled.mean(axis=1, keepdims=True)

        prediction = relative.T @ signals[:-1] / N_PERIODS
        u, _, vt = np.linalg.svd(prediction)

        loadings = vt[:N_PORTFOLIOS] @ signals[-1]
        q = u[:, :N_PORTFOLIOS] @ loadings / N_PORTFOLIOS
        q = q - q.mean()

        positions = MULTIPLIER * q / vol[-1]
        gross = float(np.abs(positions).sum())
        if gross > MAX_GROSS:
            # The tiny factor keeps floating-point rounding from exceeding the cap.
            positions = positions * (MAX_GROSS / gross) * (1.0 - 1e-12)

        result = dict(flat)
        for ticker, weight in zip(names, positions):
            result[ticker] = float(weight) if np.isfinite(weight) else 0.0
        return result
