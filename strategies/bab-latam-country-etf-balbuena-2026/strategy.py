"""Betting against beta on Latin American country ETFs.

Paper: Balbuena, P. F. and Roquete, R. M. (2026), "Does the betting against
beta strategy work in Latin American equity markets? Evidence from Brazil,
Chile, Mexico, and Peru", Revista Contabilidade & Financas.
doi:10.1590/1808-057x20262676

Rules (meta.json "rules"):
1. Universe: EWZ, ECH, EWW, EPU, ARGT. ILF is the regional market proxy and
   always has weight 0.
2. At each month-end, compute daily simple returns over the last 252 sessions
   for each ETF and for ILF.
3. Estimate each ETF's beta as cov(ETF, ILF) / var(ILF) over those 252
   sessions. Shrink it toward 1 in the Vasicek way:
   beta_shrunk = 0.6*beta + 0.4*1.
4. Rank the five ETFs by shrunk beta. The long leg is the 2 lowest-beta ETFs
   and the short leg is the 2 highest-beta ETFs. The middle ETF gets weight 0.
5. Leg scaling: let bL be the average shrunk beta of the long leg and bH the
   average shrunk beta of the short leg. Raw long leg weight = 1/bL and raw
   short leg weight = 1/bH. Scale both by k = 2/(1/bL + 1/bH), so total gross
   exposure is 2.
6. Within each leg, split the leg weight equally between its two ETFs. Long
   weights are positive and short weights are negative. The portfolio is
   beta-neutral against ILF by construction.
7. Hold until the next month-end rebalance. Skip an ETF with fewer than 252
   sessions of history. If fewer than 4 ETFs are available, hold cash.

Implementation notes
* The last 253 closes give the 252 daily returns. An ETF is "available" only
  if all 253 closes are present, so its returns align with ILF's on the same
  dates. If ILF itself lacks the full window or its variance is zero, hold cash.
* Covariance and variance use the same normalisation (ddof=1), so it cancels.
* Ties in shrunk beta are broken by ticker name, for determinism.
* With exactly 4 ETFs available there is no middle ETF (2 long, 2 short).
* Degenerate case not covered by the rules: if bL or bH is not positive the
  leg scaling (1/bL, 1/bH) is meaningless, so the portfolio holds cash.
  (The extraction notes suggested clipping betas at 0.1; the rules do not
  say so, so no clipping is applied.)
* The engine's one forced initial decision (not a month-end) uses the same
  calculation on the latest 252 sessions.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["EWZ", "ECH", "EWW", "EPU", "ARGT"]
MARKET = "ILF"
WINDOW = 252
SHRINK_WEIGHT = 0.6
SHRINK_TARGET = 1.0
LEG_SIZE = 2
MIN_ETFS = 4
GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["EWZ", "ECH", "EWW", "EPU", "ARGT", "ILF"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}
        window = prices.iloc[-(WINDOW + 1):]
        if len(window) < WINDOW + 1 or window[MARKET].isna().any():
            return cash

        returns = window.pct_change().iloc[1:]
        market = returns[MARKET]
        market_var = float(market.var(ddof=1))
        if not market_var > 0.0:
            return cash

        betas: dict[str, float] = {}
        for t in ETFS:
            if window[t].isna().any():
                continue
            beta = float(returns[t].cov(market, ddof=1)) / market_var
            betas[t] = SHRINK_WEIGHT * beta + (1.0 - SHRINK_WEIGHT) * SHRINK_TARGET
        if len(betas) < MIN_ETFS:
            return cash

        ranked = sorted(betas, key=lambda t: (betas[t], t))
        long_leg = ranked[:LEG_SIZE]
        short_leg = ranked[-LEG_SIZE:]
        b_low = sum(betas[t] for t in long_leg) / LEG_SIZE
        b_high = sum(betas[t] for t in short_leg) / LEG_SIZE
        if b_low <= 0.0 or b_high <= 0.0:
            return cash

        k = GROSS / (1.0 / b_low + 1.0 / b_high)
        out = dict(cash)
        for t in long_leg:
            out[t] = float(k / b_low / LEG_SIZE)
        for t in short_leg:
            out[t] = float(-k / b_high / LEG_SIZE)
        return out
