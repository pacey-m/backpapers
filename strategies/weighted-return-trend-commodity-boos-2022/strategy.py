"""Commodity trend-following as a weighted sum of past daily returns.

Paper: Boos, D. and Grob, L. (2022), "Tracking speculative trading",
Journal of Financial Markets. doi:10.1016/j.finmar.2022.100774

Rules (meta.json "rules"):
1. Universe: the 19 commodity futures listed in instruments. Decide on the last
   session of each week.
2. For each market compute daily returns of the back-adjusted front contract
   over the last 250 sessions.
3. Signal: S = sum over k=1..250 of w_k * r_(t-k+1), where k=1 is the latest
   day. The weights are w_k = (k/60) * exp(-k/60), normalised so that
   sum |w_k| = 1. This hump-shaped profile stands in for the paper's estimated
   ridge weights and gives most weight to returns from about 1 to 4 months ago.
4. Standardise: z = S / (60-session standard deviation of daily returns,
   annualised, divided by the sqrt of 52 to match weekly scale). Clip z to the
   range [-2, 2].
5. Weight: raw_i = z_i * (10% / annualised 60-session volatility of market i),
   which makes each position proportional to the signal and inversely
   proportional to volatility.
6. Scale all raw weights together so that the sum of absolute weights equals at
   most 2; if the sum is below 2, leave the weights unscaled.
7. Hold the weights until the next weekly decision. Positions can be long or
   short. Cash earns nothing.

Implementation notes
* Daily returns are simple returns of the back-adjusted series (pct_change),
  which are real returns of the contract held.
* The 60-session standard deviation uses the latest 60 daily returns (sample
  standard deviation, ddof=1). Annualised volatility = daily sd * sqrt(252).
* Rule 4 is implemented as written: the denominator is
  daily sd * sqrt(252) / sqrt(52). (The extraction notes suggested dividing by
  the plain daily sd instead; the rules take precedence. The two differ by a
  constant factor sqrt(252/52), which only matters through the clip at +/-2.)
* A market with fewer than 250 valid returns in the window, or with a zero or
  non-finite volatility, gets weight 0.
* lookback = 260 sessions (251 prices give the 250 daily returns).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_RETURNS = 250
DECAY = 60.0
VOL_WINDOW = 60
Z_CLIP = 2.0
TARGET_VOL = 0.10
MAX_GROSS = 2.0
ANNUAL = 252.0
WEEKS = 52.0

_K = np.arange(1, N_RETURNS + 1, dtype=float)
_W_RAW = (_K / DECAY) * np.exp(-_K / DECAY)
KERNEL = _W_RAW / np.abs(_W_RAW).sum()  # KERNEL[0] applies to the latest return


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "HO=F", "RB=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices.pct_change().iloc[1:]
        raw: dict[str, float] = {}
        for t in self.universe:
            if t not in returns.columns:
                raw[t] = 0.0
                continue
            r = returns[t].iloc[-N_RETURNS:].to_numpy(dtype=float)
            if len(r) < N_RETURNS or not np.all(np.isfinite(r)):
                raw[t] = 0.0
                continue
            signal = float(np.dot(KERNEL, r[::-1]))
            daily_sd = float(np.std(r[-VOL_WINDOW:], ddof=1))
            ann_vol = daily_sd * math.sqrt(ANNUAL)
            if not math.isfinite(ann_vol) or ann_vol <= 0.0:
                raw[t] = 0.0
                continue
            z = signal / (ann_vol / math.sqrt(WEEKS))
            z = max(-Z_CLIP, min(Z_CLIP, z))
            w = z * TARGET_VOL / ann_vol
            raw[t] = float(w) if math.isfinite(w) else 0.0

        gross = sum(abs(w) for w in raw.values())
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0
        return {t: float(w * scale) for t, w in raw.items()}
