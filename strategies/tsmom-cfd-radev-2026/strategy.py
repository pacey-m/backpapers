"""Retail-CFD time-series momentum on indices, commodities and currencies.

Paper: Radev, V. (2026), "What Survives at a Retail Broker? Four Published
Trading Anomalies Re-tested on CFD Data with Spread, Commission and Overnight
Financing", SSRN 7772040. doi:10.2139/ssrn.7772040

Rules (meta.json "rules"):
1. Universe: the 19 ETFs listed in instruments. An ETF takes part on a decision
   date only if it has at least 253 sessions of closes up to that date.
2. On the last session of each month, compute each ETF's 12-month return as its
   close today divided by its close 252 sessions earlier, minus 1.
3. The signal is +1 if the 12-month return is above 0, -1 if it is below 0, and
   0 if it equals 0 exactly (no position).
4. Compute each ETF's volatility as the standard deviation of its last 63 daily
   simple returns. If it is zero or missing, the ETF gets no position.
5. Raw weight = signal / volatility for each eligible ETF.
6. Scale all raw weights by one common factor so that the sum of absolute
   weights equals 1.0 (100% of NAV gross). This gives each position the same
   risk budget and uses no leverage.
7. Hold these weights until the next month-end. Capital not needed as margin
   for short positions stays as uninvested cash.

Implementation notes
* "Close 252 sessions earlier" is prices.iloc[-253]; an ETF needs 253 valid
  closes in the window (lookback = 300 rows) to take part.
* Volatility is the sample standard deviation (pandas default, ddof=1) of the
  last 63 daily simple returns from adjusted closes; all 63 must be valid.
* If no ETF has a non-zero raw weight, every weight is 0 (all cash).
* The engine's forced first decision is not a month-end; there the latest
  close stands in for the month-end close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 252
VOL_WINDOW = 63
GROSS = 1.0


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "DIA", "IWM", "EWG", "EWU", "EWJ", "EWQ",
        "GLD", "SLV", "USO", "UNG", "CPER",
        "FXE", "FXB", "FXY", "FXA", "FXC", "FXF",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            col = prices[t]
            if len(col) < MOM_SESSIONS + 1 or col.iloc[-(MOM_SESSIONS + 1):].isna().any():
                continue
            now = float(col.iloc[-1])
            past = float(col.iloc[-(MOM_SESSIONS + 1)])
            if past <= 0.0:
                continue
            ret = now / past - 1.0
            signal = 1.0 if ret > 0.0 else (-1.0 if ret < 0.0 else 0.0)
            if signal == 0.0:
                continue
            daily = col.pct_change().iloc[-VOL_WINDOW:]
            if len(daily) < VOL_WINDOW or daily.isna().any():
                continue
            vol = float(daily.std())
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            raw[t] = signal / vol

        total = sum(abs(w) for w in raw.values())
        out = {t: 0.0 for t in self.universe}
        if total > 0.0 and math.isfinite(total):
            for t, w in raw.items():
                out[t] = float(GROSS * w / total)
        return out
