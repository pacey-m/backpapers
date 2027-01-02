"""Path-efficiency long-short cross-asset trend (SPE).

Paper: Lee, J. (2026), "Two Frequencies of Institutional Friction: Path-Efficient
Cross-Asset Momentum and Month-End Rebalancing Flows", Zenodo (working paper).
doi:10.5281/zenodo.25828536

Rules (meta.json "rules"):
1. Trade 12 ETFs: SPY, QQQ, IWM, EFA, EEM, VNQ, TLT, IEF, TIP, LQD, GLD and DBC.
   Decide once a month on the close of the last trading day; trades execute at
   the next session's close. ^IRX is a signal only and always has weight 0.
2. For each ETF and each day s, the daily excess return is its simple
   adjusted-close return minus the daily risk-free rate
   rf(s) = max(^IRX close two sessions earlier, 0) / (100 * 252). Forward-fill
   missing ^IRX values.
3. For L = 63, 126 and 252 sessions ending on the decision date, compute
   SPE(L) = (sum of the last L daily excess returns) / (sum of their absolute
   values), which lies between -1 and +1. The signal SPE is the simple average
   of the three. If there are fewer than 252 excess returns for any ETF, hold no
   positions.
4. For each ETF, volatility sigma is the standard deviation (sample, our choice)
   of its last 60 daily simple returns, times sqrt(252), with a floor of 0.04.
5. Conviction is c = tanh(SPE / 0.10). The unscaled weight of each ETF is
   c / sigma, across all 12 ETFs; positive values are long and negative values
   are short.
6. Estimate the sample covariance S of the 12 ETFs' daily simple returns (not
   excess returns, our choice) over the last 60 sessions, and shrink it:
   Sigma = 0.8 * S + 0.2 * diag(S). Multiply all unscaled weights by
   0.10 / sqrt(252 * w' Sigma w), so that ex-ante annualised volatility is 10%.
   If the sum of absolute weights then exceeds 1.8, scale all weights down
   proportionally so that it equals 1.8.
7. Hold these positions until the next month-end decision, letting weights drift
   with prices in between. There are no stops or other filters.

Implementation notes
* SPE(L) is 0 when the sum of absolute excess returns is zero.
* If w' Sigma w is zero or not finite, all weights are zero.
* lookback = 260 sessions covers the 252 excess returns plus the price needed for
  the first return and the two-session lag of the risk-free rate.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied to the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ", "TLT", "IEF", "TIP", "LQD", "GLD", "DBC"]
RATE_TICKER = "^IRX"
SESSIONS_PER_YEAR = 252
RATE_LAG = 2
SPE_WINDOWS = (63, 126, 252)
VOL_WINDOW = 60
VOL_FLOOR = 0.04
CONVICTION_SCALE = 0.10
SHRINKAGE = 0.2
TARGET_VOL = 0.10
MAX_GROSS = 1.8


class Strategy(BaseStrategy):
    universe = ETFS + [RATE_TICKER]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        returns = prices[ETFS].pct_change()
        rf = prices[RATE_TICKER].ffill().shift(RATE_LAG).clip(lower=0.0) / (100 * SESSIONS_PER_YEAR)
        excess = returns.sub(rf, axis=0)

        longest = max(SPE_WINDOWS)
        if (excess.iloc[-longest:].count() < longest).any():
            return flat

        spe_sum = pd.Series(0.0, index=ETFS)
        for length in SPE_WINDOWS:
            window = excess.iloc[-length:]
            path = window.abs().sum()
            spe_sum = spe_sum + (window.sum() / path.where(path > 0.0)).fillna(0.0)
        spe = spe_sum / len(SPE_WINDOWS)

        recent = returns.iloc[-VOL_WINDOW:]
        sigma = (recent.std(ddof=1) * math.sqrt(SESSIONS_PER_YEAR)).clip(lower=VOL_FLOOR)
        raw = np.tanh(spe.to_numpy() / CONVICTION_SCALE) / sigma.to_numpy()

        sample_cov = np.cov(recent.to_numpy(), rowvar=False, ddof=1)
        cov = (1.0 - SHRINKAGE) * sample_cov + SHRINKAGE * np.diag(np.diag(sample_cov))
        variance = float(SESSIONS_PER_YEAR * (raw @ cov @ raw))
        if not math.isfinite(variance) or variance <= 0.0:
            return flat

        scaled = raw * (TARGET_VOL / math.sqrt(variance))
        gross = float(np.abs(scaled).sum())
        if gross > MAX_GROSS:
            scaled = scaled * (MAX_GROSS / gross)

        target = {t: float(w) for t, w in zip(ETFS, scaled)}
        target[RATE_TICKER] = 0.0
        return target
