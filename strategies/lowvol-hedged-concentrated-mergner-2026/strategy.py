"""Beta-hedged low-volatility S&P 500 stocks.

Paper: Mergner, S. (2026), "Low-volatility Investing in a Concentrated Market:
The Shortfall since 2019 and the Limits of Diversification under Benchmark
Constraints", SSRN working paper. doi:10.2139/ssrn.7804158

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, plus SPY as the hedge
   instrument.
2. Rebalance on the last session of each month, with trades executed by the
   engine at the next close.
3. For each member with a full 252-session history of adjusted closes, compute
   the standard deviation of daily returns over the last 252 sessions.
4. Select the 20% of eligible stocks with the lowest volatility and weight them
   equally, for a total long weight of +1.0.
5. Estimate the basket's beta: build the equal-weight daily return series of
   the selected stocks over the last 252 sessions, then compute
   cov(basket, SPY) / var(SPY) over the same window.
6. Clip the beta to [0, 1]. Set the SPY weight to minus that beta.
7. Total gross exposure is at most 2. The strategy holds no cash-earning leg.

Implementation notes
* 252 daily returns need 253 closes. A stock is eligible only if all 253
  closes in that window are present and positive; stocks with any missing
  data in the window are skipped.
* Volatility is the sample standard deviation (ddof=1) of the 252 simple
  daily returns. Covariance and variance for the beta also use ddof=1.
* The basket's daily return is the plain average of the selected stocks'
  daily returns (equal weight each day).
* The number selected is floor(20% of eligible stocks), at least 1. Ties in
  volatility are broken by ticker (alphabetical) for determinism.
* If the beta cannot be estimated (NaN, e.g. missing SPY data or zero SPY
  variance), the SPY weight is -0.8 (fallback from the extraction notes).
* Gross exposure is 1 + beta <= 2, so no scaling is needed.
* The forced first decision is not a month-end; the same rules apply there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
WINDOW = 252
QUANTILE = 0.20
LONG_WEIGHT = 1.0
BETA_MIN = 0.0
BETA_MAX = 1.0
FALLBACK_HEDGE = -0.8


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(WINDOW + 1):]
        if len(window) < WINDOW + 1:
            return {}

        stock_px = window.drop(columns=[HEDGE], errors="ignore")
        valid = stock_px.notna().all() & (stock_px > 0).all()
        eligible = sorted(str(c) for c in stock_px.columns[valid])
        if not eligible:
            return {}

        rets = stock_px[eligible].pct_change().iloc[1:]
        vol = rets.std(ddof=1).sort_index()
        vol = vol[vol.notna()]
        if vol.empty:
            return {}

        n_pick = max(1, int(math.floor(len(vol) * QUANTILE)))
        ranked = pd.DataFrame({"ticker": vol.index, "vol": vol.to_numpy()})
        ranked = ranked.sort_values(["vol", "ticker"], kind="mergesort")
        picked = list(ranked["ticker"].iloc[:n_pick])

        w_each = LONG_WEIGHT / len(picked)
        out: dict[str, float] = {t: float(w_each) for t in picked}

        beta = float("nan")
        if HEDGE in window.columns:
            spy_ret = window[HEDGE].pct_change().iloc[1:]
            basket = rets[picked].mean(axis=1)
            if spy_ret.notna().all() and basket.notna().all():
                var_spy = float(spy_ret.var(ddof=1))
                if var_spy > 0.0 and math.isfinite(var_spy):
                    beta = float(basket.cov(spy_ret, ddof=1)) / var_spy

        if math.isfinite(beta):
            hedge = -min(max(beta, BETA_MIN), BETA_MAX)
        else:
            hedge = FALLBACK_HEDGE
        out[HEDGE] = float(hedge)
        return out
