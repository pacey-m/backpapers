"""Crypto upside-shock reversal (idiosyncratic variance).

Paper: Pan, Y. and Zhai, J. (2026), "Short-sale Constraints and the Return
Predictability of Idiosyncratic Variance: Evidence from Crypto Perpetuals",
SSRN 7783478. doi:10.2139/ssrn.7783478

Rules (meta.json "rules"):
1. Universe: the listed crypto pairs. A coin is eligible on a decision date only
   if it has at least 60 days of prior history.
2. Decision weekly on the last session of each week. Use daily closes.
3. For each coin compute daily log returns. Over the trailing 60 days, regress
   the coin's returns on BTC-USD returns (OLS with intercept) and take the
   residuals. BTC-USD itself uses its raw return as the residual and is not
   ranked.
4. Shock score per coin = the sum of the residuals over the last 7 days, divided
   by the standard deviation of that coin's 60-day residuals times sqrt(7), so
   it is scaled by idiosyncratic volatility.
5. Rank the eligible coins other than BTC-USD by shock score. Short the top
   third (largest upside shocks) with equal weights summing to -0.5. Long the
   bottom third (most negative shocks) with equal weights summing to +0.5.
6. Hold for one week and then recompute. Net exposure is about zero and gross
   exposure is 1.0. Do not use leverage beyond this.

Implementation notes
* Crypto calendar: every UTC day is a session; the weekly decision is on Sunday.
* The window is the 60 daily log returns ending on the decision date
  (lookback = 61 closes). A coin is eligible only if all 60 returns (and BTC's)
  are available and its close on the decision date is priced; coins with any
  missing price in the window are dropped.
* The residual standard deviation is the sample standard deviation (ddof=1) of
  the 60 OLS residuals. Coins with zero residual volatility are skipped.
* BTC-USD is the market factor only; it is never ranked, so it is never held.
* With fewer than 6 eligible non-BTC coins, hold no positions. Tercile size
  k = floor(n / 3), at least 2. Ties are broken by ticker name.
* Weights are set from scratch each week; unselected coins get 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "BTC-USD"
WINDOW = 60
SHOCK_DAYS = 7
MIN_COINS = 6
MIN_K = 2
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
        "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
        "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
    ]
    rebalance = "W"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < WINDOW + 1 or MARKET not in prices.columns:
            return flat

        window = prices.iloc[-(WINDOW + 1):].astype(float)
        logp = np.log(window.where(window > 0))
        rets = logp.diff().iloc[1:]

        mkt = rets[MARKET].to_numpy()
        if not np.all(np.isfinite(mkt)):
            return flat
        x = np.column_stack([np.ones(WINDOW), mkt])

        scores: dict[str, float] = {}
        for t in self.universe:
            if t == MARKET or t not in rets.columns:
                continue
            y = rets[t].to_numpy()
            if not np.all(np.isfinite(y)):
                continue
            beta, _, _, _ = np.linalg.lstsq(x, y, rcond=None)
            resid = y - x @ beta
            sd = float(np.std(resid, ddof=1))
            if not math.isfinite(sd) or sd <= 0.0:
                continue
            score = float(resid[-SHOCK_DAYS:].sum()) / (sd * math.sqrt(SHOCK_DAYS))
            if math.isfinite(score):
                scores[t] = score

        n = len(scores)
        if n < MIN_COINS:
            return flat
        k = max(n // 3, MIN_K)

        ranked = sorted(scores.items(), key=lambda kv: (kv[1], kv[0]))
        longs = [t for t, _ in ranked[:k]]
        shorts = [t for t, _ in ranked[-k:]]

        out = dict(flat)
        for t in longs:
            out[t] = SIDE_GROSS / k
        for t in shorts:
            out[t] = -SIDE_GROSS / k
        return out
