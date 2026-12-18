"""Fractionally differenced momentum timing on Indonesian equities (EIDO).

Paper: Putra, C. A. N. (2026), "Endogenous Signal Extraction, Fractional
Differencing, and Ensemble Machine Learning for Cross-Asset Expected Return
Forecasting", SSRN working paper. doi:10.2139/ssrn.7796963

Rules (meta.json "rules"):
1. Each week, on the last session of the week, take the log adjusted close of
   EIDO for the available history (about 700 sessions at most).
2. Compute the fixed-window fractionally differenced series with d=0.4. The
   weights are w_0=1 and w_k=-w_{k-1}*(d-k+1)/k, truncated once |w_k|<1e-4.
   Apply them to the log prices.
3. Compute three signals, each +1 if positive and -1 otherwise. S1 is the latest
   fracdiff value minus its 63-session-ago value. S2 is the latest fracdiff
   value minus its 252-day rolling mean. S3 is the 126-session log return of
   the price.
4. Score = S1 + S2 + S3. If the score is at least 1 (at least two of the three
   signals positive), the target weight is +1.0 EIDO. Otherwise the weight is 0
   and the capital stays in cash.
5. Cash earns nothing. No shorts and no leverage.

Implementation notes
* Weights are generated until the first |w_k| < 1e-4; that term and all later
  ones are dropped (about 280 terms at d=0.4). Per the extraction notes the
  window is capped at 400 terms.
* fracdiff_t = sum_k w_k * log(P_{t-k}), computed only where the full window is
  available (fixed-window method).
* "252-day rolling mean" is read as the mean of the last 252 fracdiff values,
  the latest included. "63-session-ago value" is the fracdiff value 63 rows
  before the latest.
* If the history is shorter than the window plus 252 sessions (extraction
  notes), or any input is not finite, the strategy stays in cash.
* A signal of exactly zero counts as -1 ("+1 if positive, -1 otherwise").
* The target weight is re-sent each week (a "target weight" rule), so a small
  drift trade back to 1.0 can occur at each weekly rebalance.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
D = 0.4
THRESHOLD = 1e-4
MAX_TERMS = 400
S1_LAG = 63
S2_WINDOW = 252
S3_LAG = 126
LONG_WEIGHT = 1.0


def _fracdiff_weights(d: float, threshold: float, max_terms: int) -> np.ndarray:
    w = [1.0]
    k = 1
    while len(w) < max_terms:
        nxt = -w[-1] * (d - k + 1) / k
        if abs(nxt) < threshold:
            break
        w.append(nxt)
        k += 1
    return np.array(w, dtype=float)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna().to_numpy(dtype=float)
        w = _fracdiff_weights(D, THRESHOLD, MAX_TERMS)
        if len(close) < len(w) + S2_WINDOW or not np.all(close > 0):
            return {TICKER: 0.0}

        logp = np.log(close)
        # out[i] = sum_k w[k] * logp[i + L - 1 - k]  (fixed window, valid part only)
        fd = np.convolve(logp, w, mode="valid")
        if len(fd) < S2_WINDOW or len(fd) <= S1_LAG or len(logp) <= S3_LAG:
            return {TICKER: 0.0}

        s1_raw = fd[-1] - fd[-1 - S1_LAG]
        s2_raw = fd[-1] - fd[-S2_WINDOW:].mean()
        s3_raw = logp[-1] - logp[-1 - S3_LAG]
        raws = (s1_raw, s2_raw, s3_raw)
        if not all(np.isfinite(r) for r in raws):
            return {TICKER: 0.0}

        score = sum(1 if r > 0 else -1 for r in raws)
        return {TICKER: LONG_WEIGHT if score >= 1 else 0.0}
