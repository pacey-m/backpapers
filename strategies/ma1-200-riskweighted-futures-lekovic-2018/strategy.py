"""1-200 moving-average rule on multi-asset futures, inverse-volatility weights.

Paper: Lekovic, M. (2018), "Evidence for and Against the Validity of Efficient
Market Hypothesis", Economic Themes 56(3), 369-387. doi:10.2478/ethemes-2018-0022
(The paper is a review citing the Brock et al. 1992 1-200 rule; applying it to
futures with inverse-volatility weights is the library's extension.)

Rules (meta.json "rules"):
1. Universe: ES, NQ, ZN, ZB, GC, HG, CL, NG, ZC, ZS, 6E, 6J front-month futures
   (the =F tickers).
2. Each session (daily rebalance), for each market build a cumulative price
   index from the back-adjusted daily returns, to avoid level problems from
   back-adjustment. Compute the 200-session simple moving average of this
   index, including today's value.
3. Signal s = +1 if today's index close is above its 200-day average,
   otherwise s = -1. A market with fewer than 200 sessions of history gets
   weight 0.
4. Estimate each market's volatility as the standard deviation of its daily
   returns over the last 60 sessions.
5. Raw weight = s / vol. Scale all raw weights by one common factor so that the
   sum of absolute weights equals 1.5. Cap any single market's absolute weight
   at 0.25 before scaling and renormalise once.
6. Target weights are held until the next day's recomputation. Trades execute
   at the next session's close.
7. Expected to be short roughly 30-40% of the time per market. There is no
   cash-yield assumption.

Implementation notes
* The index is cumprod(1 + daily return), starting at 1.0 on the first priced
  row of the window, so it has one value per priced session.
* "History" = priced sessions in the window; a market needs 200 index values
  (and 61 prices for the 60 returns used in the volatility).
* Rule 5 reading (simplest consistent with "cap before scaling"): normalise the
  raw weights to a sum of absolute weights of 1, cap each absolute weight at
  0.25, renormalise once to a sum of 1, then multiply by 1.5. With few eligible
  markets the renormalisation can push a weight back above the cap; it is
  renormalised only once, as the rule says.
* Volatility is the sample standard deviation (ddof=1). A market with zero or
  undefined volatility gets weight 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 200
VOL_WINDOW = 60
GROSS_TARGET = 1.5
CAP = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "ZN=F", "ZB=F", "GC=F", "CL=F",
                "HG=F", "NG=F", "ZC=F", "ZS=F", "6E=F", "6J=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            p = prices[t].dropna()
            if len(p) < SMA_WINDOW or len(p) < VOL_WINDOW + 1:
                continue
            rets = p.pct_change().iloc[1:]
            index = pd.concat([pd.Series([1.0]), (1.0 + rets).cumprod().reset_index(drop=True)],
                              ignore_index=True)
            sma = float(index.iloc[-SMA_WINDOW:].mean())
            last = float(index.iloc[-1])
            vol = float(rets.iloc[-VOL_WINDOW:].std(ddof=1))
            if not (math.isfinite(sma) and math.isfinite(last) and math.isfinite(vol)) or vol <= 0.0:
                continue
            s = 1.0 if last > sma else -1.0
            raw[t] = s / vol

        weights = {t: 0.0 for t in self.universe}
        total = sum(abs(w) for w in raw.values())
        if total <= 0.0:
            return weights
        norm = {t: w / total for t, w in raw.items()}
        capped = {t: math.copysign(min(abs(w), CAP), w) for t, w in norm.items()}
        total_capped = sum(abs(w) for w in capped.values())
        if total_capped <= 0.0:
            return weights
        for t, w in capped.items():
            weights[t] = float(w / total_capped * GROSS_TARGET)
        return weights
