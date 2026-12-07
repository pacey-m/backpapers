"""Recovery Frontier Drawdown Exposure Rule (South African equities).

Paper: Flint, E., Chikurunhe, F. and van Schaik, L. (2026), "Understanding
Drawdowns: Evidence, Models and Decision Rules", SSRN 7685787.
doi:10.2139/ssrn.7685787

Rules (meta.json "rules"):
1. Instrument: EZA (adjusted daily closes). Decisions are made every session
   (daily rebalance).
2. On each decision date t, set the running peak M to the highest adjusted close
   over the trailing 504 sessions, including today; use all available history
   if there are fewer than 504 sessions. Compute the drawdown depth in log
   terms: d = ln(M / P_t), where P_t is today's close (d >= 0).
3. Estimate annualised volatility sigma as the standard deviation of the last
   63 daily log returns times sqrt(252).
4. Assume a fixed long-run Sharpe ratio SR = 0.4. Set the annualised log drift
   mu = SR * sigma - 0.5 * sigma^2.
5. Recovery horizon T = 1 year. Compute the recovery probability as the
   probability that a Brownian motion with drift mu and volatility sigma,
   starting at 0, reaches level d within T:
   P = N((mu*T - d) / (sigma*sqrt(T)))
       + exp(2*mu*d / sigma^2) * N((-d - mu*T) / (sigma*sqrt(T))),
   where N is the standard normal CDF. If d = 0 (at the peak), P = 1.
6. If P >= 0.5 (the investor threshold), the target weight in EZA is 1.0.
   Otherwise the target weight is 0 and the capital sits in cash, which earns
   nothing.
7. Return 'no change' when the target equals the current position. Trades
   execute at the next session's close.

Implementation notes
* lookback = 504 sessions, so the window passed in is exactly the trailing
  504-session peak window (or all history if shorter).
* d = max(0, ln(M / P_t)). The standard deviation is the sample (ddof=1) one.
* The second term exp(2*mu*d/sigma^2) * N(z2) is computed in log space (with the
  log capped at 700) to avoid overflow; N is computed with math.erfc for
  accuracy in the tails. P is clipped to [0, 1].
* Fewer than 64 closes (63 log returns): hold no position. If sigma is zero or
  not finite, the current position is kept (return None).
* The current position is read from ctx.holdings; when the target matches it,
  the strategy returns None so the drifting position is not rebalanced.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
PEAK_WINDOW = 504
VOL_WINDOW = 63
SHARPE = 0.4
HORIZON = 1.0
THRESHOLD = 0.5
MAX_LOG_EXP = 700.0


def _norm_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def _recovery_probability(d: float, mu: float, sigma: float, t: float) -> float:
    if d <= 0.0:
        return 1.0
    s = sigma * math.sqrt(t)
    first = _norm_cdf((mu * t - d) / s)
    n2 = _norm_cdf((-d - mu * t) / s)
    second = 0.0
    if n2 > 0.0:
        log_term = 2.0 * mu * d / sigma ** 2 + math.log(n2)
        second = math.exp(min(log_term, MAX_LOG_EXP))
    return min(max(first + second, 0.0), 1.0)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = PEAK_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        close = prices[TICKER].dropna()
        if len(close) < VOL_WINDOW + 1:
            return {TICKER: 0.0} if held else None

        price = float(close.iloc[-1])
        peak = float(close.max())
        d = max(0.0, math.log(peak / price))

        log_ret = np.log(close.iloc[-(VOL_WINDOW + 1):]).diff().dropna()
        sigma = float(log_ret.std()) * math.sqrt(252.0)
        if not math.isfinite(sigma) or sigma <= 0.0:
            return None

        mu = SHARPE * sigma - 0.5 * sigma ** 2
        p = _recovery_probability(d, mu, sigma, HORIZON)

        invest = p >= THRESHOLD
        if invest == held:
            return None
        return {TICKER: 1.0 if invest else 0.0}
