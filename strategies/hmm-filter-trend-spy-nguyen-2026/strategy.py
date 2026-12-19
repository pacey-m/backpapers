"""Hidden-regime filter trend following on the S&P 500.

Paper: Nguyen, D. (2026), "Exploratory Trend Following under a Hidden Regime
Switching Model", SSRN working paper. doi:10.2139/ssrn.7671642

Rules (meta.json "rules"):
1. Instrument: SPY only, long or flat (weight 1.0 or 0.0). Cash earns nothing.
2. Model parameters, fixed in the code: annual bull drift mu1=+0.15, annual
   bear drift mu0=-0.25, switching intensities bull-to-bear 0.5 per year and
   bear-to-bull 2.0 per year. These imply a stationary bull probability of 0.8.
3. Each day, take the last 700 sessions of SPY adjusted closes and compute
   daily log returns r_t. Estimate volatility sigma as the standard deviation
   of the last 250 daily returns, annualised by sqrt(252).
4. Run the filter on the daily returns from the start of the window.
   Initialise p=0.8 (bull probability). For each return: (1) predict,
   p_pred = p*(1-0.5/252) + (1-p)*(2.0/252). (2) Update with Gaussian
   likelihoods L1 = N(r; mu1/252, sigma^2/252) and L0 = N(r; mu0/252,
   sigma^2/252), p = p_pred*L1 / (p_pred*L1 + (1-p_pred)*L0).
5. Decide on the final p of each day. If currently flat and p > 0.7, go long
   100% SPY. If currently long and p < 0.4, go to 100% cash. Otherwise keep
   the current position (return no change). Start flat.
6. Execution is at the next session's close, per the engine.

Implementation notes
* The Bayes update is done in log-odds form: logit(p) = logit(p_pred) + LLR,
  with LLR = log L1 - log L0 = ((r - m0)^2 - (r - m1)^2) / (2 v), v = sigma^2/252.
  This is algebraically identical to rule 4; the LLR is clipped to +/-50 for
  numerical stability (p_pred is always inside [2/252, 1 - 0.5/252], so its
  logit is finite).
* sigma uses the sample standard deviation (ddof=1) of the last 250 log
  returns; sigma^2/252 is then just the daily sample variance.
* The current position is read from ctx.holdings; no SPY holding (including
  the first call) means flat. If sigma cannot be computed (zero or NaN), the
  position is left unchanged.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
WINDOW = 700
VOL_WINDOW = 250
DAYS = 252.0
MU_BULL = 0.15
MU_BEAR = -0.25
LAMBDA_BULL_TO_BEAR = 0.5
LAMBDA_BEAR_TO_BULL = 2.0
P_INIT = 0.8
BUY_THRESHOLD = 0.7
SELL_THRESHOLD = 0.4
LLR_CLIP = 50.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].iloc[-WINDOW:].dropna()
        rets = np.log(closes).diff().dropna().to_numpy(dtype=float)
        if len(rets) < 2:
            return None

        sigma = float(np.std(rets[-VOL_WINDOW:], ddof=1)) * math.sqrt(DAYS)
        if not math.isfinite(sigma) or sigma <= 0.0:
            return None
        var_d = sigma ** 2 / DAYS
        m1 = MU_BULL / DAYS
        m0 = MU_BEAR / DAYS
        stay_bull = 1.0 - LAMBDA_BULL_TO_BEAR / DAYS
        to_bull = LAMBDA_BEAR_TO_BULL / DAYS

        p = P_INIT
        for r in rets:
            p_pred = p * stay_bull + (1.0 - p) * to_bull
            llr = ((r - m0) ** 2 - (r - m1) ** 2) / (2.0 * var_d)
            llr = min(max(llr, -LLR_CLIP), LLR_CLIP)
            x = math.log(p_pred / (1.0 - p_pred)) + llr
            p = 1.0 / (1.0 + math.exp(-x))

        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if not is_long and p > BUY_THRESHOLD:
            return {TICKER: 1.0}
        if is_long and p < SELL_THRESHOLD:
            return {TICKER: 0.0}
        return None
