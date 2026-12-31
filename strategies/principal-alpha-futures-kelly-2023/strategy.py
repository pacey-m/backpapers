"""Principal alpha portfolios: momentum cross-predictability across futures.

Paper: Kelly, B., Malamud, S. and Pedersen, L. H. (2023), "Principal
Portfolios", The Journal of Finance 78(1), 347-387. doi:10.1111/jofi.13199

Rules (meta.json "rules"):
1. Universe: the 39 listed front-month futures. At each month-end decision date
   t, use the N markets that have complete daily history over the whole window
   needed below.
2. Risk scaling: for any date d, sigma_i(d) is the annualised standard deviation
   of market i's daily returns over the 60 sessions ending at d (our choice).
   Every 20-session cumulative return of market i used below is divided by
   sigma_i at the signal date it belongs to (our choice of how to scale).
3. Signal at date d: compute each market's cumulative return over the 20
   sessions ending at d and divide it by sigma_i(d).
4. Rank these values across the N markets (1 = lowest), divide the rank by N and
   subtract the cross-sectional mean, giving a signal vector S(d) between about
   -0.5 and +0.5 that sums to zero.
5. Training returns: for k = 1..30, R_k is each market's cumulative return from
   session t-1-20k to session t-1-20(k-1), divided by sigma_i(t-1-20k).
   Subtract the cross-sectional mean of the scaled returns from each market's
   value. The most recent training return therefore ends at session t-1.
6. Prediction matrix: Pi = (1/30) * sum over k = 1..30 of R_k S_k', using 30
   non-overlapping 20-session periods (our choice of length; the paper uses
   120). S_k is the signal at session t-1-20k, the close at which the return
   period R_k starts.
7. One-session buffer: the training sample stops at session t-1, one session
   before the decision date. The forecast uses the current signal S(t), so
   session t's return is in no training pair.
8. Antisymmetric part: A = (Pi - Pi')/2. Its singular values come in equal pairs
   lambda_j. For each of the three largest pairs, take a unit right singular
   vector x_j and set y_j = A x_j / lambda_j (also unit length and orthogonal to
   x_j). The principal alpha portfolio has position matrix
   L_j = x_j y_j' - y_j x_j', so its weight vector today is
   w_j = (S(t)'x_j) y_j - (S(t)'y_j) x_j.
9. Combine the three portfolios with equal weight: w = (w_1 + w_2 + w_3)/3. This
   is long-short, sums to zero in risk-scaled units, and needs no further hedge.
10. Convert to notional weights: h_i = w_i / sigma_i(t), then rescale so that the
    sum of absolute values of h equals 2 (our choice). Markets not in the N get
    zero. Hold until the next month-end.

Implementation notes
* Session offsets count rows of ``prices``; t is the last row. The oldest price
  needed is at t-661 (signal date t-601 plus 60 daily returns), so a market is
  used only if it has a price on each of those 662 rows.
* Isolated missing days are forward-filled first (at most one day in a row; a
  longer gap excludes the market). lookback has one spare row so that the oldest
  needed row can be filled too.
* A market is also excluded if sigma is zero or not finite on any signal date
  used. With fewer than 10 markets left, nothing is held.
* Rank ties get average ranks.
* The singular values are sorted and paired, so the right singular vectors at
  indices 0, 2 and 4 represent the three largest pairs. L_j does not depend on
  the rotation chosen within a pair. y' A x = |A x|^2 / lambda is positive by
  construction. A pair with a numerically zero lambda is skipped.
* Gross exposure is set a hair below 2 so rounding cannot exceed the limit.
* The engine's forced initial decision need not be a month-end; the same
  calculation is applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
PERIOD = 20
N_PERIODS = 30
N_PAIRS = 3
MIN_MARKETS = 10
SESSIONS_PER_YEAR = 252
# Rows t-661 .. t: oldest training signal date, its volatility window, and t-1.
ROWS_NEEDED = 1 + PERIOD * N_PERIODS + VOL_WINDOW + 1
FFILL_LIMIT = 1
LAMBDA_TOL = 1e-10  # relative to the largest singular value
GROSS = 2.0 - 1e-9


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
    lookback = ROWS_NEEDED + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        filled = prices.reindex(columns=self.universe).ffill(limit=FFILL_LIMIT)
        window = filled.iloc[-ROWS_NEEDED:]
        if len(window) < ROWS_NEEDED:
            return flat
        window = window.loc[:, window.notna().all()]

        # Signal rows: t-1-20k for k = 1..30 (training), then t (forecast).
        t = ROWS_NEEDED - 1
        train_rows = t - 1 - PERIOD * np.arange(1, N_PERIODS + 1)
        signal_rows = np.append(train_rows, t)

        daily = window.pct_change()
        vol = daily.rolling(VOL_WINDOW).std() * math.sqrt(SESSIONS_PER_YEAR)
        sigma = vol.iloc[signal_rows].to_numpy()
        usable = (np.isfinite(sigma) & (sigma > 0.0)).all(axis=0)
        n_markets = int(usable.sum())
        if n_markets < MIN_MARKETS:
            return flat
        names = list(window.columns[usable])
        px = window.to_numpy()[:, usable]
        sigma = sigma[:, usable]

        # Cross-sectionally ranked, demeaned momentum signals.
        momentum = (px[signal_rows] / px[signal_rows - PERIOD] - 1.0) / sigma
        ranks = pd.DataFrame(momentum).rank(axis=1, method="average").to_numpy()
        signal = ranks / n_markets
        signal = signal - signal.mean(axis=1, keepdims=True)

        # Returns following each training signal, scaled and demeaned.
        returns = (px[train_rows + PERIOD] / px[train_rows] - 1.0) / sigma[:-1]
        returns = returns - returns.mean(axis=1, keepdims=True)

        pi = returns.T @ signal[:-1] / N_PERIODS
        anti = (pi - pi.T) / 2.0
        _, lambdas, vt = np.linalg.svd(anti)

        today = signal[-1]
        combined = np.zeros(n_markets)
        for pair in range(N_PAIRS):
            index = 2 * pair
            lam = lambdas[index]
            if lam <= LAMBDA_TOL * lambdas[0]:
                continue
            x = vt[index]
            y = anti @ x / lam
            combined = combined + (today @ x) * y - (today @ y) * x
        combined = combined / N_PAIRS

        notional = combined / sigma[-1]
        gross = float(np.abs(notional).sum())
        if not math.isfinite(gross) or gross <= 0.0:
            return flat
        notional = notional * (GROSS / gross)

        for name, value in zip(names, notional):
            flat[name] = float(value)
        return flat
