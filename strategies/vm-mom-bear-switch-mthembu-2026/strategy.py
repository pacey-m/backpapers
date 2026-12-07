"""Volatility-managed momentum with a two-year bear-market switch.

Paper: Mthembu, S. (2026), "Six Remixed Anomalies, One Frozen Test:
Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the
Month Does Not", Zenodo. doi:10.5281/zenodo.24629009

Rules (meta.json "rules"):
1. Rebalance on the last session of each month; signals use closes up to and
   including that date.
2. Bear-market switch: compute SPY's return over the last 504 sessions (close
   today divided by close 504 sessions ago, minus 1). If it is negative, set all
   weights to zero (all cash) and stop.
3. Momentum signal: for each current S&P 500 member with a valid close 252
   sessions ago and 21 sessions ago, momentum = close 21 sessions ago / close
   252 sessions ago - 1 (12-month return skipping the latest month). Drop
   members missing either price.
4. Rank the members by momentum. The long leg is the top decile (10% of
   eligible stocks, rounded down, at least 1); the short leg is the bottom
   decile, of the same size.
5. Unscaled portfolio: each long stock gets +1/N_long and each short stock gets
   -1/N_short, so the long leg sums to +1 and the short leg to -1.
6. Volatility estimate: compute this unscaled portfolio's hypothetical daily
   returns over the last 126 sessions, using the current weights and each
   stock's daily simple returns. Treat missing returns as 0. Annualised
   volatility sigma = standard deviation of these daily returns times sqrt(252).
7. Scaling: k = min(0.12 / sigma, 1). The final weights are k times the
   unscaled weights, so gross exposure is at most 2. If sigma is zero or not
   finite, hold cash.
8. SPY's weight is always 0. Any capital not used by the scaled long-short book
   stays in cash, which earns nothing.

Implementation notes
* DEVIATION FORCED BY THE DATA: the SP500 index universe has prices only from
  2016-01-04, so the engine allows a lookback of at most 502 sessions. The
  window therefore holds 502 closes, and the bear-market switch uses SPY's
  return over the last 501 sessions (close today / close 501 sessions ago - 1),
  the longest span that fits, instead of 504 sessions (a difference of three
  sessions out of about two years). meta.rules rule 2 and the deviations list
  should be updated to say 501 sessions.
* Per the extraction notes: if fewer closes than the switch needs are
  available, the switch is treated as off when at least 252 SPY closes exist,
  otherwise the strategy holds cash.
* "Close N sessions ago" is row -(N+1) of the window (row -1 is today).
* Ties in momentum are broken by ticker (alphabetical) for determinism. With
  fewer than 2 eligible stocks the strategy holds cash (the legs would overlap).
* Daily returns are close / previous close - 1; NaN or non-finite returns are 0.
  The standard deviation is the sample one (ddof=1).
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
LOOKBACK = 502                 # engine maximum for the SP500 universe
BEAR_WINDOW = LOOKBACK - 1     # 501 sessions: longest return that fits the window
MOM_LONG = 252
MOM_SKIP = 21
DECILE = 0.10
VOL_WINDOW = 126
TARGET_VOL = 0.12
MAX_SCALE = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash: dict[str, float] = {}

        # Rule 2: bear-market switch on SPY's two-year (501-session) return.
        spy = prices[MARKET].dropna()
        if len(spy) >= BEAR_WINDOW + 1:
            if float(spy.iloc[-1]) / float(spy.iloc[-(BEAR_WINDOW + 1)]) - 1.0 < 0.0:
                return cash
        elif len(spy) < MOM_LONG:
            return cash

        if len(prices) < MOM_LONG + 1:
            return cash

        # Rule 3: 12-1 momentum for members with both prices.
        members = [c for c in prices.columns if c != MARKET]
        px = prices[members]
        p_old = px.iloc[-(MOM_LONG + 1)]
        p_skip = px.iloc[-(MOM_SKIP + 1)]
        valid = p_old.notna() & p_skip.notna() & (p_old > 0)
        mom = (p_skip[valid] / p_old[valid] - 1.0)
        mom = mom[np.isfinite(mom.to_numpy(dtype=float))]
        if len(mom) < 2:
            return cash

        # Rule 4: deciles, ties broken by ticker.
        n = max(1, int(math.floor(DECILE * len(mom))))
        frame = pd.DataFrame({"mom": mom.to_numpy(dtype=float), "ticker": list(mom.index)})
        longs = list(frame.sort_values(["mom", "ticker"], ascending=[False, True])["ticker"].iloc[:n])
        shorts = list(frame.sort_values(["mom", "ticker"], ascending=[True, True])["ticker"].iloc[:n])

        # Rule 5: unscaled weights.
        unscaled = pd.Series(0.0, index=pd.Index(sorted(set(longs) | set(shorts))))
        for t in longs:
            unscaled[t] = unscaled[t] + 1.0 / len(longs)
        for t in shorts:
            unscaled[t] = unscaled[t] - 1.0 / len(shorts)

        # Rule 6: hypothetical daily returns over the last 126 sessions.
        window = px[list(unscaled.index)].iloc[-(VOL_WINDOW + 1):]
        rets = (window / window.shift(1) - 1.0).iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan).fillna(0.0)
        port = rets.to_numpy(dtype=float) @ unscaled.to_numpy(dtype=float)
        if len(port) < 2:
            return cash
        sigma = float(np.std(port, ddof=1)) * math.sqrt(252.0)

        # Rule 7: scale to the volatility target, capped at 1.
        if not math.isfinite(sigma) or sigma <= 0.0:
            return cash
        k = min(TARGET_VOL / sigma, MAX_SCALE)

        # Rule 8: SPY never traded.
        out = {str(t): float(k * w) for t, w in unscaled.items() if w != 0.0}
        out[MARKET] = 0.0
        return out
