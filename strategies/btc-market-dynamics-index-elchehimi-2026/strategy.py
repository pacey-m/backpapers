"""Bitcoin Market Dynamics Index (MDI) regime filter.

Paper: El Chehimi, M. (2026), "The Behavioral Architecture of Financial Value
and Systemic Uncertainty Bitcoin", Zenodo. doi:10.5281/zenodo.24829195

Rules (meta.json "rules"):
1. Use daily closes of BTC-USD on the crypto calendar, where each UTC day is
   one session. At each daily decision, compute four component scores, each
   bounded between -1 and +1.
2. Trend score: +1 if today's close is above its 200-day simple moving average
   of closes (today and the 199 days before), otherwise -1.
3. Momentum score: +1 if the 30-day return (today's close divided by the close
   30 days earlier, minus 1) is positive, otherwise -1.
4. Volatility score: compute 20-day realised volatility as the standard
   deviation of the last 20 daily log returns. Compute the median of that
   20-day volatility series over the last 180 days, including today. The score
   is +1 if today's 20-day volatility is at or below that median, otherwise -1.
5. Investor-behaviour score: compute the 14-day RSI with simple averages of the
   gains and losses over the last 14 daily close-to-close changes. The score is
   (RSI - 50) / 50. If the average loss is zero, RSI is 100.
6. Market Dynamics Index (MDI) = 0.25 x trend score + 0.25 x momentum score
   + 0.25 x volatility score + 0.25 x behaviour score.
7. If MDI > 0, the target weight in BTC-USD is 1.0 (100% of NAV). Otherwise the
   target weight is 0 and the rest of the capital is held in cash, which earns
   nothing.
8. Return a target weight only when it differs from the current position;
   otherwise return no change. There is no leverage and no short selling.

Implementation notes
* Signals use daily closes only (one row per UTC day).
* The 20-day volatility is the sample standard deviation (ddof=1) of daily log
  returns; it is not annualised (annualising would not change the comparison
  with its median).
* The 30-day return compares today's close with the close 30 rows earlier.
* RSI gains/losses are simple close-to-close price changes over the last 14
  changes (15 closes).
* MDI must be strictly positive to go long; MDI = 0 means cash.
* The volatility median needs 180 volatility values, i.e. 200 closes; the SMA
  needs 200 closes. If any component cannot be computed (short history or NaN),
  the target is 0.
* "Current position" is read from ctx.holdings: long if the BTC-USD weight is
  positive. A long target while long, or a flat target while flat, returns None.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SMA_DAYS = 200
MOM_DAYS = 30
VOL_DAYS = 20
VOL_MEDIAN_DAYS = 180
RSI_DAYS = 14
COMPONENT_WEIGHT = 0.25
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 260

    def _mdi(self, close: pd.Series) -> float | None:
        close = close.dropna()
        need = max(SMA_DAYS, VOL_DAYS + VOL_MEDIAN_DAYS, MOM_DAYS + 1, RSI_DAYS + 1)
        if len(close) < need or (close <= 0).any():
            return None
        today = float(close.iloc[-1])

        # Trend
        sma = float(close.iloc[-SMA_DAYS:].mean())
        trend = 1.0 if today > sma else -1.0

        # Momentum
        past = float(close.iloc[-(MOM_DAYS + 1)])
        momentum = 1.0 if today / past - 1.0 > 0.0 else -1.0

        # Volatility
        log_ret = np.log(close).diff()
        vol = log_ret.rolling(VOL_DAYS).std().iloc[-VOL_MEDIAN_DAYS:]
        if vol.isna().any():
            return None
        vol_today = float(vol.iloc[-1])
        vol_median = float(vol.median())
        volatility = 1.0 if vol_today <= vol_median else -1.0

        # Investor behaviour (RSI)
        changes = close.diff().iloc[-RSI_DAYS:]
        avg_gain = float(changes.clip(lower=0.0).sum()) / RSI_DAYS
        avg_loss = float((-changes).clip(lower=0.0).sum()) / RSI_DAYS
        if avg_loss == 0.0:
            rsi = 100.0
        else:
            rsi = 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)
        behaviour = (rsi - 50.0) / 50.0

        mdi = COMPONENT_WEIGHT * (trend + momentum + volatility + behaviour)
        return mdi if np.isfinite(mdi) else None

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        mdi = self._mdi(prices[TICKER])
        target = LONG_WEIGHT if (mdi is not None and mdi > 0.0) else 0.0
        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if (target > 0.0) == is_long:
            return None
        return {TICKER: float(target)}
