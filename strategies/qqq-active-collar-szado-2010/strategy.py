"""Active QQQ collar (delta-replicated) with momentum and volatility signals.

Paper: Szado, E. and Schneeweis, T. (2010), "Loosening Your Collar: Alternative
Implementations of QQQ Collars", The Journal of Trading 5(2).
doi:10.3905/jot.2010.5.2.035

Rules (meta.json "rules"):
1. Each calendar month is one collar cycle. The roll date R is the first session
   of the current calendar month. The strikes are set from data up to and
   including R's close and stay fixed until the next roll date.
2. Momentum signal at R: momentum is positive if QQQ's close on R is above the
   simple average of its last 50 daily closes (including R), otherwise negative.
3. Base strikes at R, with S_R the QQQ close on R: if momentum is positive, put
   strike Kp = 0.97 x S_R and call moneyness = 1.03; if momentum is negative,
   put strike Kp = 0.99 x S_R and call moneyness = 1.01.
4. Volatility signal at R: take the mean and standard deviation of the last 252
   daily closes of ^VXN (including R). If ^VXN on R is above mean + 1 standard
   deviation, add 0.01 to the call moneyness. If it is below mean - 1 standard
   deviation, subtract 0.01. Otherwise leave it unchanged. The call strike is
   Kc = call moneyness x S_R.
5. Every session t, let n be the number of sessions since R (0 on R),
   tau = max(21 - n, 1) / 252, S the QQQ close on t and
   sigma = ^VXN close on t / 100.
6. For a strike K compute
   d1 = (ln(S / K) + 0.5 x sigma^2 x tau) / (sigma x sqrt(tau)), with zero
   interest rate and dividend yield, and let N be the standard normal
   distribution function.
7. Set the QQQ weight to the delta of long stock, long put and short call:
   w = N(d1 at Kp) - N(d1 at Kc), clipped to the range 0 to 1. The rest of the
   capital stays in cash. ^VXN always has weight 0.
8. Rebalance daily to the new weight. The exposure is partial most of the time:
   on average well over a third of the capital (often more than half) is
   expected to be out of the market, rising towards fully out or fully in only
   near the end of a cycle.

Implementation notes
* R is the first row of the window in the decision date's year and month, and
  all R-based values are recomputed from the history on every call.
* S and S_R both come from the same adjusted close series.
* Missing ^VXN values are forward-filled. The standard deviation is the sample
  one (ddof=1).
* The weight is zero if there are fewer than 252 ^VXN or 50 QQQ observations up
  to R, if a needed price is missing, or if sigma is not positive.
* The second part of rule 8 describes the expected exposure; it adds no
  condition to the calculation.
* lookback = 300 sessions covers the 252 observations up to R plus the rest of
  the month.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 50
VOL_DAYS = 252
CYCLE_SESSIONS = 21
YEAR_SESSIONS = 252
PUT_MONEYNESS_UP = 0.97
CALL_MONEYNESS_UP = 1.03
PUT_MONEYNESS_DOWN = 0.99
CALL_MONEYNESS_DOWN = 1.01
VOL_BAND_STDS = 1.0
CALL_VOL_STEP = 0.01


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _d1(spot: float, strike: float, sigma: float, tau: float) -> float:
    return (math.log(spot / strike) + 0.5 * sigma ** 2 * tau) / (sigma * math.sqrt(tau))


class Strategy(BaseStrategy):
    universe = ["QQQ", "^VXN"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"QQQ": 0.0, "^VXN": 0.0}

        in_month = (prices.index.year == ctx.date.year) & (prices.index.month == ctx.date.month)
        cycle_dates = prices.index[in_month]
        if len(cycle_dates) == 0:
            return flat
        roll_date = cycle_dates[0]
        sessions_since_roll = len(cycle_dates) - 1

        qqq = prices["QQQ"]
        vxn = prices["^VXN"].ffill()
        qqq_to_roll = qqq.loc[:roll_date].dropna()
        vxn_to_roll = vxn.loc[:roll_date].dropna()
        if len(qqq_to_roll) < SMA_DAYS or len(vxn_to_roll) < VOL_DAYS:
            return flat

        spot_roll = float(qqq.loc[roll_date])
        spot = float(qqq.iloc[-1])
        sigma = float(vxn.iloc[-1]) / 100.0
        if not (spot_roll > 0.0 and spot > 0.0 and sigma > 0.0):
            return flat

        # Strikes, fixed for the whole cycle.
        sma = float(qqq_to_roll.iloc[-SMA_DAYS:].mean())
        if spot_roll > sma:
            put_moneyness, call_moneyness = PUT_MONEYNESS_UP, CALL_MONEYNESS_UP
        else:
            put_moneyness, call_moneyness = PUT_MONEYNESS_DOWN, CALL_MONEYNESS_DOWN

        vol_window = vxn_to_roll.iloc[-VOL_DAYS:]
        vol_mean = float(vol_window.mean())
        vol_std = float(vol_window.std(ddof=1))
        vol_roll = float(vol_window.iloc[-1])
        if vol_roll > vol_mean + VOL_BAND_STDS * vol_std:
            call_moneyness += CALL_VOL_STEP
        elif vol_roll < vol_mean - VOL_BAND_STDS * vol_std:
            call_moneyness -= CALL_VOL_STEP

        put_strike = put_moneyness * spot_roll
        call_strike = call_moneyness * spot_roll

        # Delta of long stock, long put and short call.
        tau = max(CYCLE_SESSIONS - sessions_since_roll, 1) / YEAR_SESSIONS
        delta = _norm_cdf(_d1(spot, put_strike, sigma, tau)) - _norm_cdf(
            _d1(spot, call_strike, sigma, tau)
        )
        weight = min(max(delta, 0.0), 1.0)
        return {"QQQ": float(weight), "^VXN": 0.0}
