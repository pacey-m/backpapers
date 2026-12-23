"""Currency exposure to relative uncertainty (FX-volatility proxy) long-short.

Paper: Fan, M. and Liu, J. (2026), "Exposure, Not Level: Economic Policy
Uncertainty and Currency Premia", SSRN 7810979. doi:10.2139/ssrn.7810979

Rules (meta.json "rules"):
1. Convert each pair to the return of the foreign currency against USD: for
   EUR_USD, GBP_USD, AUD_USD and NZD_USD use the pair's daily return; for
   USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK use the negative of the
   pair's daily return.
2. Each day, compute the global uncertainty proxy U_t as the cross-sectional
   average over the 9 currencies of the 21-day realised volatility of daily
   currency returns. Define the shock dU_t as the 5-day change in U_t, using
   non-overlapping weekly (5-weekday) observations.
3. At each month-end, for each currency regress its weekly (5-day) return on dU
   over the last 500 weekdays (about 100 weekly observations). The slope is the
   exposure beta_i.
4. Rank the currencies by beta_i. A more negative beta means a more adverse
   exposure and a higher expected return.
5. Go long the 3 currencies with the lowest (most negative) beta, each at weight
   +1/3, and short the 3 currencies with the highest beta, each at weight -1/3,
   in USD terms. Gross exposure is 2.
6. To express a currency long or short with a USD_xxx pair, flip the sign of the
   weight. The three middle currencies get weight 0.
7. Rebalance at each month-end and hold until the next month-end. The expected
   time in the market is 100%, with no cash.

Implementation notes
* Realised volatility is the 21-day standard deviation of the daily currency
  returns of rule 1 (not annualised; scaling does not change the ranking).
* Weekly sampling (extraction notes): U is sampled at every 5th weekday counting
  back from the decision date; dU is the difference of consecutive samples. The
  weekly currency return is the 5-day sum of daily log currency returns over the
  same interval (the change in log price between consecutive samples, sign
  flipped for USD_xxx pairs).
* The last 100 weekly intervals (500 weekdays) are used. Each currency's beta is
  the OLS slope with intercept, cov(R, dU) / var(dU), over observations where
  both are known. If fewer than 60 observations are available for any currency,
  or dU has zero variance, no positions are held.
* Ranking is ascending by (beta, pair name), so ties break by pair name: the
  first 3 are long, the last 3 short.
* The engine's forced first decision is not a month-end; the same rule is applied
  with the decision date as the latest sample. Carry is earned by the engine.
* lookback = 560 weekdays covers 500 weekdays of samples plus the 21-day
  volatility warm-up.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 21
STEP = 5
N_WEEKS = 100
MIN_OBS = 60
N_SIDE = 3
LEG_WEIGHT = 1.0 / 3.0
USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
                "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
    rebalance = "M"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[self.universe]
        sign = pd.Series({t: (1.0 if t in USD_QUOTE else -1.0) for t in self.universe})

        daily = px.pct_change() * sign
        vol = daily.rolling(VOL_WINDOW).std()
        u = vol.mean(axis=1, skipna=False)
        log_ccy = np.log(px) * sign

        n = len(px)
        positions = list(range(n - 1, -1, -STEP))[: N_WEEKS + 1][::-1]
        du = u.iloc[positions].diff()
        ret = log_ccy.iloc[positions].diff()

        betas: dict[str, float] = {}
        for t in self.universe:
            pair = pd.DataFrame({"x": du, "y": ret[t]}).dropna()
            if len(pair) < MIN_OBS:
                return {}
            x = pair["x"].to_numpy(dtype=float)
            y = pair["y"].to_numpy(dtype=float)
            xc = x - x.mean()
            var_x = float((xc ** 2).sum())
            if not np.isfinite(var_x) or var_x <= 0.0:
                return {}
            beta = float((xc * (y - y.mean())).sum()) / var_x
            if not np.isfinite(beta):
                return {}
            betas[t] = beta

        ranked = sorted(self.universe, key=lambda t: (betas[t], t))
        out = {t: 0.0 for t in self.universe}
        for t in ranked[:N_SIDE]:
            out[t] = float(LEG_WEIGHT * sign[t])
        for t in ranked[-N_SIDE:]:
            out[t] = float(-LEG_WEIGHT * sign[t])
        return out
