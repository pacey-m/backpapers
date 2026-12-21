"""Factor-level low-beta spread on factor ETFs.

Paper: Blitz, D. C. (2023), "The Cross-Section of Factor Returns",
The Journal of Portfolio Management. doi:10.3905/jpm.2023.1.556

Rules (meta.json "rules"):
1. Universe of ranked assets: MTUM, QUAL, VLUE, USMV, IWM, IWD, IWF. SPY is
   the market proxy and is never traded (weight 0).
2. At each month-end (last NYSE session of the month), compute daily simple
   returns of each ETF and of SPY over the last 252 sessions.
3. For each ETF, estimate beta as cov(ETF return, SPY return) / var(SPY return)
   over those 252 sessions (OLS slope with intercept).
4. Rank the 7 ETFs by beta. Long leg: the 2 lowest-beta ETFs, 0.25 weight each
   (0.5 gross total). Short leg: the 2 highest-beta ETFs, -0.25 each (-0.5 gross
   total). The 3 middle ETFs get weight 0.
5. Total gross exposure is 1.0 and net exposure is 0; remaining capital stays
   in cash earning nothing.
6. Hold the weights until the next month-end, then recompute and rebalance.
   Ties are broken alphabetically by ticker.
7. Do not trade until at least 252 sessions of history are available for all
   ETFs.

Implementation notes
* Returns are daily simple returns of adjusted closes; the last 253 closes give
  the 252 returns. lookback = 260 so the window always holds them; the engine's
  late-start logic ensures full history before the first decision (rule 7).
* Beta = sample covariance / sample variance (same ddof), i.e. the OLS slope.
* Long leg: first 2 by (beta ascending, ticker). Short leg: first 2 by
  (beta descending, ticker) among the remaining ETFs, so a tie can never put
  one ETF in both legs.
* If the window is too short, SPY variance is zero or any beta is not finite,
  the strategy holds nothing (all weights 0).
* The engine's forced first decision is not a month-end; the same rule is
  applied to the latest 252 returns there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RANKED = ["MTUM", "QUAL", "VLUE", "USMV", "IWM", "IWD", "IWF"]
MARKET = "SPY"
WINDOW = 252
N_LEG = 2
LEG_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["MTUM", "QUAL", "VLUE", "USMV", "IWM", "IWD", "IWF", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < WINDOW + 1:
            return out
        rets = prices.iloc[-(WINDOW + 1):].pct_change().iloc[1:]
        mkt = rets[MARKET]
        var_m = float(mkt.var())
        if not math.isfinite(var_m) or var_m <= 0.0:
            return out
        betas: dict[str, float] = {}
        for t in RANKED:
            b = float(rets[t].cov(mkt)) / var_m
            if not math.isfinite(b):
                return out
            betas[t] = b
        longs = sorted(RANKED, key=lambda t: (betas[t], t))[:N_LEG]
        rest = [t for t in RANKED if t not in longs]
        shorts = sorted(rest, key=lambda t: (-betas[t], t))[:N_LEG]
        for t in longs:
            out[t] = LEG_WEIGHT
        for t in shorts:
            out[t] = -LEG_WEIGHT
        out[MARKET] = 0.0
        return out
