"""Mean-variance price-of-risk timing on non-equity futures.

Paper: Basak, S. and Chabakauri, G. (2010), "Dynamic Mean-Variance Asset
Allocation", Review of Financial Studies. doi:10.1093/rfs/hhq028

Rules (meta.json "rules"):
1. Trade at each month-end. Treat each of the five futures (ZN=F, GC=F, CL=F,
   ZC=F, 6E=F) separately, using its daily simple returns from the back-adjusted
   closes available up to the decision date (the whole history window passed to
   the strategy, missing prices dropped).
2. Volatility for day t: the sample standard deviation of the 63 daily returns
   before day t (day t excluded), times the square root of 252, with a floor of
   2% a year.
3. Standardised shock for day t: z_t = r_t / (volatility_t / sqrt(252)),
   clipped to the range -5 to +5.
4. Model constants (the same for all markets, annual units): the latent price of
   risk reverts to a long-run value of zero at speed lambda = 1 and has a
   stationary standard deviation of 0.5 (shock variance eta^2 = 0.5). The
   steady-state filter gain is k = sqrt(lambda^2 + eta^2) - lambda = 0.22474,
   and lambda_star = lambda + k = 1.22474.
5. Filtered price of risk: start at X = 0 on the last day without a full
   63-return volatility window, then update every following day:
   X_t = (1 - lambda_star/252) * X_(t-1) + k * z_t / sqrt(252). Use the value on
   the decision date.
6. Hedging multiplier with an investment horizon H = 1 year:
   M = 1 - k * (1 - exp(-2 * lambda_star * H)) / lambda_star, about 0.832.
7. Target weight of each market (notional as a fraction of NAV):
   w = M * X / (gamma * sigma), with risk aversion gamma = 4 for every market and
   sigma the 63-day annualised volatility of the latest 63 returns, including
   the decision date, with the same 2% floor. Positive X means long, negative X
   means short.
8. A market with fewer than 315 daily returns in the window (63 for volatility
   plus 252 for the filter) gets weight 0.
9. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so that it equals 2. Otherwise leave them as they are; unused
   capital is not invested.

Implementation notes
* The rules do not fix the history length. lookback = 750 sessions (about three
  years), so the filter's zero starting value has little remaining influence.
* The filter is recomputed from the window on every call; no state is kept.
* k and lambda_star use their exact values, sqrt(1.5) - 1 and sqrt(1.5).
* The engine's forced initial decision (not a month-end) is treated like any
  other decision date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 63
MIN_RETURNS = 315
DAYS_PER_YEAR = 252
VOL_FLOOR = 0.02
SHOCK_CLIP = 5.0
LAMBDA = 1.0
ETA_SQUARED = 0.5
GAIN = math.sqrt(LAMBDA ** 2 + ETA_SQUARED) - LAMBDA
LAMBDA_STAR = LAMBDA + GAIN
HORIZON = 1.0
HEDGE_MULTIPLIER = 1.0 - GAIN * (1.0 - math.exp(-2.0 * LAMBDA_STAR * HORIZON)) / LAMBDA_STAR
RISK_AVERSION = 4.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "ZC=F", "6E=F"]
    rebalance = "M"
    lookback = 750

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets = {t: self._target(prices[t].dropna()) for t in self.universe}
        gross = sum(abs(w) for w in targets.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            targets = {t: w * scale for t, w in targets.items()}
        return targets

    def _target(self, closes: pd.Series) -> float:
        returns = closes.pct_change().dropna()
        if len(returns) < MIN_RETURNS:
            return 0.0

        annualise = math.sqrt(DAYS_PER_YEAR)

        # Lagged volatility: the 63 returns before each day.
        lagged_vol = (returns.rolling(VOL_WINDOW).std().shift(1) * annualise).clip(lower=VOL_FLOOR)
        shocks = (returns / (lagged_vol / annualise)).clip(lower=-SHOCK_CLIP, upper=SHOCK_CLIP)

        decay = 1.0 - LAMBDA_STAR / DAYS_PER_YEAR
        price_of_risk = 0.0
        for shock in shocks.iloc[VOL_WINDOW:].to_numpy():
            price_of_risk = decay * price_of_risk + GAIN * float(shock) / annualise

        sigma = max(float(returns.iloc[-VOL_WINDOW:].std()) * annualise, VOL_FLOOR)
        weight = HEDGE_MULTIPLIER * price_of_risk / (RISK_AVERSION * sigma)
        return float(weight) if math.isfinite(weight) else 0.0
