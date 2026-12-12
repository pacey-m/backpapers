"""Crypto momentum with a dead zone and two-day confirmation.

Paper: Pindza, E. (2026), "Signal Confirmation and Whipsaw Losses in
Cryptocurrency Momentum Strategies", Asia-Pacific Financial Markets.
doi:10.1007/s10690-026-09669-0

Rules (meta.json "rules"):
1. Universe: the 17 crypto pairs listed. On each daily decision date, an asset
   is eligible if it has at least 61 daily closes. N is the number of eligible
   assets on that date.
2. Signal: for each eligible asset, compute the 30-day momentum
   m = ln(P_t / P_{t-30}) from daily closes (30 calendar-day sessions).
3. Dead zone: compute the daily log-return standard deviation over the last 30
   sessions, sigma. Set the band half-width to h = 0.25 * sigma * sqrt(30). The
   raw signal is +1 if m > h, -1 if m < -h, and 0 otherwise.
4. Confirmation: an asset that is currently out (cash) switches to long only if
   the raw signal was +1 on both the current day and the previous day. An asset
   that is currently long switches to cash only if the raw signal was -1 on both
   the current day and the previous day. In all other cases the asset keeps its
   previous state.
5. Initial state: every asset starts in cash. An asset that becomes newly
   eligible also starts in cash.
6. Weights: each asset in the long state gets weight 1/N. Assets in the cash
   state get 0. Unused weight stays in uninvested cash, which earns nothing.
   Weights are reset to exactly 1/N every day, so drift is rebalanced daily.
   There are no shorts and no leverage.

Implementation notes
* Crypto calendar: every UTC day is a session; ``rebalance = "D"``.
* The long/cash state is not stored between calls (strategies must be
  stateless). It is rebuilt on every call by replaying rules 3-5 over the
  ``prices`` window, so the same input always gives the same output. Closes
  are counted inside the window, so the replay starts at the 61st row of the
  window. Because the state after any two consecutive +1 days is long and
  after any two consecutive -1 days is cash, whatever the starting state, the
  replay matches the full-history state once such a pair occurs within the
  ~60 replayed days (it almost always does).
* An asset with a missing close on a day is ineligible that day (raw signal 0,
  state reset to cash). On the decision date it gets weight 0 and is not
  counted in N.
* On an asset's first eligible day the previous day's raw signal counts as 0
  (the asset was not eligible), so it cannot switch to long that day.
* sigma uses the sample standard deviation (ddof = 1) of the last 30 daily log
  returns. If sigma is 0 or NaN, or m is NaN, the raw signal is 0.
* lookback = 120 days: 61 rows for eligibility plus about 60 days of replay.
* Every call returns the full target (1/N or 0 for every coin), so positions
  are reset to exactly 1/N daily, as rule 6 says.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_DAYS = 30
VOL_DAYS = 30
BAND_MULT = 0.25
MIN_CLOSES = 61


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
        "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
        "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
    ]
    rebalance = "D"
    lookback = 120

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices.reindex(columns=self.universe)
        valid_px = px.where(px > 0)
        logp = np.log(valid_px)

        mom = logp - logp.shift(MOM_DAYS)
        sigma = logp.diff().rolling(VOL_DAYS).std()
        half_width = BAND_MULT * sigma * math.sqrt(MOM_DAYS)

        ok = mom.notna() & sigma.notna() & (sigma > 0)
        raw = pd.DataFrame(
            np.where(ok & (mom > half_width), 1, np.where(ok & (mom < -half_width), -1, 0)),
            index=px.index, columns=px.columns,
        )

        present = valid_px.notna()
        eligible = present & (present.cumsum() >= MIN_CLOSES)

        last_eligible = eligible.iloc[-1]
        n = int(last_eligible.sum())
        if n == 0:
            return {t: 0.0 for t in self.universe}

        result: dict[str, float] = {}
        for t in self.universe:
            elig = eligible[t].to_numpy()
            sig = raw[t].to_numpy()
            state = False
            prev_raw = 0
            prev_elig = False
            for i in range(len(elig)):
                if not elig[i]:
                    state, prev_raw, prev_elig = False, 0, False
                    continue
                r = int(sig[i])
                if not prev_elig:
                    state = False
                elif not state and r == 1 and prev_raw == 1:
                    state = True
                elif state and r == -1 and prev_raw == -1:
                    state = False
                prev_raw, prev_elig = r, True
            result[t] = 1.0 / n if (state and bool(last_eligible[t])) else 0.0
        return result
