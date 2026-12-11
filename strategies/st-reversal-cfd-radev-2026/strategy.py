"""Short-term reversal on a multi-asset CFD-style ETF universe.

Paper: Radev, V. (2026), "What Survives at a Retail Broker? Four Published
Trading Anomalies Re-tested on CFD Data with Spread, Commission and Overnight
Financing", SSRN working paper. doi:10.2139/ssrn.7772040

Rules (meta.json "rules"):
1. The universe has 19 ETFs: SPY, QQQ, DIA, IWM, EWG, EWU, EWJ, EWQ, EWL, EWA,
   EWH, FXI, GLD, SLV, USO, UNG, CPER, FXE, FXY.
2. The strategy decides on every session (daily rebalance).
3. For each ETF, compute the 5-session return: close today divided by close
   5 sessions earlier, minus 1.
4. Set the signal s = -1 if the 5-session return is positive, s = +1 if it is
   negative, and s = 0 if it is exactly zero or cannot be computed.
5. For each ETF, compute the annualised volatility sigma: the standard
   deviation of the last 60 daily simple returns times sqrt(252).
6. Set the raw weight of each ETF to s * 0.20 / sigma / N, where N is the
   number of ETFs that have a valid signal and a valid sigma on that date.
   Each position therefore targets about 20%/N annualised volatility.
7. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so that it equals 2.
8. ETFs without enough history (fewer than 61 closes) get weight 0. The
   unallocated part of the capital stays in cash and earns nothing.

Implementation notes
* lookback = 61 sessions: 61 closes give the 60 daily returns for sigma and
  include the close 5 sessions back for the signal.
* An ETF is "valid" (counted in N) when its last 61 closes are all present
  and positive, so the 5-session return is computable, and its sigma is
  finite and above zero. An ETF whose 5-session return is exactly zero is
  still counted in N (its signal is computable) but gets weight 0. This is
  the simplest reading of "valid signal".
* The standard deviation uses pandas' default sample estimator (ddof = 1).
* Weights are recomputed on every session, as rule 2 requires.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

REV_WINDOW = 5
VOL_WINDOW = 60
MIN_CLOSES = VOL_WINDOW + 1
TARGET_VOL = 0.20
MAX_GROSS = 2.0
ANNUAL = 252


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "DIA", "IWM",
        "EWG", "EWU", "EWJ", "EWQ", "EWL", "EWA", "EWH", "FXI",
        "GLD", "SLV", "USO", "UNG", "CPER",
        "FXE", "FXY",
    ]
    rebalance = "D"
    lookback = MIN_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < MIN_CLOSES:
            return out

        window = prices.iloc[-MIN_CLOSES:]
        signals: dict[str, float] = {}
        sigmas: dict[str, float] = {}
        for t in self.universe:
            if t not in window.columns:
                continue
            px = window[t]
            if px.isna().any() or (px <= 0).any():
                continue
            rets = px.pct_change().iloc[1:]
            sigma = float(rets.std()) * math.sqrt(ANNUAL)
            if not np.isfinite(sigma) or sigma <= 0.0:
                continue
            ret5 = float(px.iloc[-1] / px.iloc[-1 - REV_WINDOW] - 1.0)
            if not np.isfinite(ret5):
                continue
            signals[t] = -1.0 if ret5 > 0 else (1.0 if ret5 < 0 else 0.0)
            sigmas[t] = sigma

        n = len(signals)
        if n == 0:
            return out

        for t, s in signals.items():
            out[t] = float(s * TARGET_VOL / sigmas[t] / n)

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: float(w * scale) for t, w in out.items()}
        return out
