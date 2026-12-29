"""Risk parity with a 200-day trend filter on stocks, Treasuries and gold.

Paper: Zhao, S. (2026), "The Overnight Gap Reversal Anomaly in US Equity
Sectors: Microstructure Evidence, Multi-Factor Alpha, and Portable Alpha
Integration with Multi-Asset Risk Parity (2000-2026)", Zenodo (working paper).
doi:10.5281/zenodo.25434509

Rules (meta.json "rules"):
1. On the last trading session of each month, for each of SPY, TLT and GLD,
   compute the volatility of its daily returns over the last 63 sessions, ending
   on that date (sample standard deviation of simple close-to-close returns; our
   choice).
2. Give each of the three ETFs a base weight proportional to 1 divided by its
   volatility, scaled so that the three base weights sum to 100% of NAV. All
   three are included in this calculation, whatever their trend. BIL is not part
   of the volatility weighting.
3. For each of SPY, TLT and GLD, compute the simple moving average of its last
   200 daily adjusted closes, including the signal date (our choice). If the
   signal-date close is below this average, set that ETF's weight to zero and add
   its base weight to BIL, which stands for 13-week Treasury bills. Otherwise (at
   or above the average) hold its base weight. The other risk ETFs' weights are
   not scaled up, so the weights of SPY, TLT, GLD and BIL always sum to 100%.
4. Rebalance to these target weights once a month. Trades execute at the close of
   the session after the signal date. There is no leverage and there are no short
   positions.

Implementation notes
* 63 returns need the last 64 closes; the average uses the last 200 closes.
* The one-session execution lag is the engine's own, so no extra lag is added.
* BIL has no volatility or trend calculation.
* If any of SPY, TLT or GLD lacks 200 closes, or has no positive finite
  volatility, everything goes to BIL (not expected with the warm-up data).
* The engine's one forced initial decision, before OOS_START, is not a
  month-end; the same calculation is applied as of that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RISK_ASSETS = ["SPY", "TLT", "GLD"]
DEFENSIVE = "BIL"
VOL_WINDOW = 63
SMA_WINDOW = 200


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "GLD", "BIL"]
    rebalance = "M"
    lookback = SMA_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        all_defensive = {"SPY": 0.0, "TLT": 0.0, "GLD": 0.0, DEFENSIVE: 1.0}

        window = prices[RISK_ASSETS].iloc[-SMA_WINDOW:]
        if len(window) < SMA_WINDOW or bool(window.isna().any().any()):
            return all_defensive

        returns = window.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
        vol = returns.std(ddof=1)
        if not all(math.isfinite(vol[t]) and vol[t] > 0.0 for t in RISK_ASSETS):
            return all_defensive

        inverse = {t: 1.0 / float(vol[t]) for t in RISK_ASSETS}
        total = sum(inverse.values())
        sma = window.mean()
        close = window.iloc[-1]

        target: dict[str, float] = {}
        defensive_weight = 0.0
        for t in RISK_ASSETS:
            base = inverse[t] / total
            if close[t] < sma[t]:
                target[t] = 0.0
                defensive_weight += base
            else:
                target[t] = base
        target[DEFENSIVE] = defensive_weight
        return target
