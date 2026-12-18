"""SPY RSI and VIX gate for short-volatility exposure.

Paper: Owen, K. (2026), "Forecasting and Filtering Volatility: Path Information
and False-Alarm Control in Volatility Markets", Figshare.
doi:10.6084/m9.figshare.35342701.v1

Rules (meta.json "rules"):
1. Decide daily at the close, using adjusted daily closes of SPY, ^VIX and SVXY.
   ^VIX and SPY are signals only and always have weight 0.
2. Compute the 14-session RSI of SPY with Wilder smoothing (exponential
   smoothing with alpha = 1/14 of daily gains and losses).
3. Compute the 10-session simple moving average of the ^VIX close, including
   today.
4. If SPY RSI(14) > 50 AND ^VIX close <= its 10-session average AND ^VIX close
   < 25, set the SVXY weight to 0.5. Otherwise set it to 0 (cash).
5. Cash earns nothing. Expect to be out of the market roughly 40-50% of sessions.
6. Orders execute at the next session's close under the engine's standard cost.

Implementation notes
* Rule 4 is read literally: on every session where the gate is open, the SVXY
  target is reset to 0.5 of NAV (so drift since the last session is traded
  back); on every other session the target is 0.
* Wilder smoothing uses ewm(alpha=1/14, adjust=False) over the whole window of
  daily changes. lookback = 150 sessions gives well over the 100 sessions of
  warm-up the extraction step asked for, so the seed has negligible effect.
* If the average loss is zero the RSI is 100 (and 50 if both averages are 0).
* If any of the three closes, the RSI or the VIX average is NaN on the decision
  date, the SVXY weight is 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_PERIOD = 14
RSI_THRESHOLD = 50.0
VIX_SMA = 10
VIX_CAP = 25.0
SVXY_WEIGHT = 0.5


def _wilder_rsi(close: pd.Series, period: int) -> float:
    delta = close.diff().dropna()
    if len(delta) < period:
        return float("nan")
    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)
    avg_gain = float(gain.ewm(alpha=1.0 / period, adjust=False).mean().iloc[-1])
    avg_loss = float(loss.ewm(alpha=1.0 / period, adjust=False).mean().iloc[-1])
    if avg_loss == 0.0:
        return 50.0 if avg_gain == 0.0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ["SVXY", "SPY", "^VIX"]
    rebalance = "D"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SVXY": 0.0, "SPY": 0.0, "^VIX": 0.0}
        last = prices.iloc[-1]
        if any(math.isnan(float(last[t])) for t in self.universe):
            return flat

        rsi = _wilder_rsi(prices["SPY"].dropna(), RSI_PERIOD)
        vix_window = prices["^VIX"].iloc[-VIX_SMA:]
        if len(vix_window) < VIX_SMA or vix_window.isna().any():
            return flat
        vix = float(last["^VIX"])
        vix_sma = float(vix_window.mean())
        if math.isnan(rsi) or math.isnan(vix_sma):
            return flat

        gate_open = rsi > RSI_THRESHOLD and vix <= vix_sma and vix < VIX_CAP
        return {"SVXY": SVXY_WEIGHT if gate_open else 0.0, "SPY": 0.0, "^VIX": 0.0}
