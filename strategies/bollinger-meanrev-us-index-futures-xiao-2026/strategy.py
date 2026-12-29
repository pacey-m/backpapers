"""Bollinger Band and RSI mean reversion on US equity index futures.

Paper: 肖丽恒 (2026), "Qualitative Comparison of Trend Following and Mean
Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in
Different Market State", Finance & Economics. doi:10.61173/fe11342

Rules (meta.json "rules"):
1. The portfolio has four equal slices of 25% notional, one for each of ES=F,
   NQ=F, RTY=F and YM=F (our choice of markets and weighting; the paper trades
   only the CSI 300 Index). Each market is evaluated on its own, every session,
   using daily settlement prices.
2. For each market compute Bollinger Bands on the daily close: the middle band
   is the 20-session simple moving average including the current close, and the
   lower band is the middle band minus 2 standard deviations of the same 20
   closes (population standard deviation). The 20 sessions and the multiplier
   of 2 are our choice.
3. For each market compute a 14-session RSI as 100 - 100/(1 + RS), where RS is
   the average gain divided by the average loss of daily price changes, using
   Wilder's smoothing (period and smoothing are our choice). If the average
   loss is zero, RSI is 100.
4. Entry: if a market's slice is flat and today's close is below its lower band
   and its RSI is below 30 (threshold is our choice), go long that market with
   weight +0.25. No short positions are ever taken.
5. Exit: if a market's slice is long and today's close is at or above its
   20-session moving average, close it (our choice; the paper states no exit).
   Otherwise keep holding. A flat slice stays in cash and is not reallocated to
   other markets, so each market is expected to be out well over two thirds of
   the time.

Implementation notes
* A slice is long if ctx.holdings has a non-zero weight for that market. Entry
  is checked only for flat markets and exit only for held ones.
* On days with no entry or exit, nothing is traded (None). When any market
  enters or exits, the full target vector is returned (0.25 for each long
  market, 0 otherwise), so other long slices are also reset to 25%.
* Wilder's smoothing is seeded with the simple average of the first 14 changes
  in the window. lookback = 120 sessions lets the seed's influence die out.
* A market with fewer than 20 valid closes, or no close today, is left in its
  current state.
* Indicators use the back-adjusted settlement series.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

BB_WINDOW = 20
BB_STDEVS = 2.0
RSI_PERIOD = 14
RSI_ENTRY = 30.0
SLICE = 0.25
MIN_CLOSES = 20


def _wilder_average(values: pd.Series) -> float:
    """Latest Wilder-smoothed average, seeded with a simple average."""
    seeded = values.iloc[RSI_PERIOD - 1:].copy()
    seeded.iloc[0] = values.iloc[:RSI_PERIOD].mean()
    return float(seeded.ewm(alpha=1.0 / RSI_PERIOD, adjust=False).mean().iloc[-1])


def _rsi(close: pd.Series) -> float:
    change = close.diff().iloc[1:]
    avg_gain = _wilder_average(change.clip(lower=0.0))
    avg_loss = _wilder_average(-change.clip(upper=0.0))
    if avg_loss == 0.0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 120

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target: dict[str, float] = {}
        changed = False
        for ticker in self.universe:
            is_long = ctx.holdings.get(ticker, 0.0) != 0.0
            wants_long = is_long
            close = prices[ticker].dropna()
            if len(close) >= MIN_CLOSES and not pd.isna(prices[ticker].iloc[-1]):
                window = close.iloc[-BB_WINDOW:]
                middle = float(window.mean())
                last = float(close.iloc[-1])
                if is_long:
                    wants_long = last < middle
                else:
                    lower = middle - BB_STDEVS * float(window.std(ddof=0))
                    wants_long = last < lower and _rsi(close) < RSI_ENTRY
            if wants_long != is_long:
                changed = True
            target[ticker] = SLICE if wants_long else 0.0
        return target if changed else None
