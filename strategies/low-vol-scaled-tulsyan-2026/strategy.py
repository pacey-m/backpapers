"""Low-volatility decile spread (proxy for profitability-scaled volatility).

Paper: Tulsyan, D. P. (2026), "Profitability-Adjusted Volatility and the
Low-Risk Effect: Insights from Indian Markets", Zenodo.
doi:10.5281/zenodo.18154702

Rules (meta.json "rules"):
1. Universe: on each month-end decision date (last session of the month), take
   the S&P 500 members on that date.
2. For each member, compute daily simple returns from adjusted closes over the
   last 252 sessions up to and including the decision date. Exclude stocks with
   fewer than 200 valid daily returns in that window.
3. Signal: the sample standard deviation of those daily returns (raw
   volatility; no profitability adjustment).
4. Sort the eligible stocks by volatility into deciles. The low decile is the
   floor(N/10) stocks with the lowest volatility; the high decile is the
   floor(N/10) stocks with the highest volatility.
5. Weights: each low-decile stock gets +1/(number of low-decile stocks), so the
   long leg totals +100% of NAV. Each high-decile stock gets
   -1/(number of high-decile stocks), so the short leg totals -100% of NAV.
   All other stocks get 0. Gross exposure is 2, net exposure is 0.
6. Hold until the next month-end, then recompute and rebalance. A stock that
   leaves the index between rebalances is held until the next month-end
   decision, where it is no longer eligible.

Implementation notes
* lookback = 253 rows gives the 252 daily returns ending on the decision date.
  Returns are p_t / p_{t-1} - 1 with no forward filling, so a NaN price gives a
  NaN return; only finite returns count toward the 200-return minimum.
* Volatility is the sample standard deviation (ddof=1) of the valid returns.
* Ties in volatility are broken by ticker (alphabetical) so the result is
  deterministic.
* If fewer than 20 stocks are eligible (should not happen), the strategy holds
  nothing.
* Stocks that left the index are not in ``prices`` and are sold by the engine
  at the next month-end decision, matching rule 6.
* The engine's forced first decision is not a month-end; the same ranking is
  applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252          # daily returns in the volatility window
MIN_RETURNS = 200     # minimum valid daily returns to be eligible
MIN_ELIGIBLE = 20     # below this, hold nothing


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = (prices / prices.shift(1) - 1.0).iloc[-WINDOW:]
        returns = returns.replace([np.inf, -np.inf], np.nan)

        valid = returns.notna().sum()
        vol = returns.std(ddof=1)
        eligible = vol[(valid >= MIN_RETURNS) & vol.notna() & np.isfinite(vol)]

        n = len(eligible)
        if n < MIN_ELIGIBLE:
            return {}

        k = int(math.floor(n / 10))
        table = pd.DataFrame({"ticker": [str(t) for t in eligible.index],
                              "vol": eligible.to_numpy(dtype=float)})
        ranked = table.sort_values(["vol", "ticker"], kind="mergesort")["ticker"].tolist()

        low = ranked[:k]
        high = ranked[-k:]
        result: dict[str, float] = {t: 1.0 / k for t in low}
        for t in high:
            result[t] = -1.0 / k
        return result
