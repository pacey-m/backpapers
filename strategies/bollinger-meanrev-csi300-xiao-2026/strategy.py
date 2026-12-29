"""CSI 300 Bollinger Band and RSI mean reversion (ASHR).

Paper: 肖丽恒 (2026), "Qualitative Comparison of Trend Following and Mean
Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in
Different Market State", Finance & Economics. doi:10.61173/fe11342

Rules (meta.json "rules"):
1. Trade one instrument, ASHR, as the proxy for the CSI 300 Index. Decide after
   each daily close, using only ASHR's adjusted closes up to and including that
   day.
2. Bollinger Bands: the middle band is the simple average of the last 20 closes,
   including today's. The lower band is the middle band minus 2 times the
   standard deviation of those 20 closes (population standard deviation,
   ddof=0). The 20-day window, the multiplier of 2 and the form of the standard
   deviation are our choices.
3. RSI: compute RSI = 100 - 100 / (1 + RS), where RS is the average daily gain
   divided by the average daily loss (losses taken as positive numbers) over 14
   sessions, using Wilder smoothing (the 14-session length and the smoothing are
   our choices). If the average loss is zero, RSI is 100.
4. Entry: when no position is held, buy if today's close is strictly below the
   lower band and today's RSI is below 30 (the threshold of 30 is our choice).
5. Exit: when a position is held, sell to cash at the first daily close that is
   at or above the 20-day middle band (our choice; the paper states no exit).
   While held and below the middle band, keep the position unchanged. There is
   no stop-loss or time limit.
6. Position size: the weight is +1.0 in ASHR while a position is held and 0
   otherwise, never short (full size and long-only are our reading of the
   paper). The strategy is expected to be out of the market most of the time,
   well over two thirds of days.

Implementation notes
* The held state is read from ctx.holdings. None is returned on days with no
  entry or exit, so the position is not rebalanced. An exit day never re-enters.
* Wilder RSI: the averages are seeded with the simple mean of the first 14 daily
  changes in the window, then updated as avg = (13 * avg + x) / 14 over the rest
  of the window. With 260 rows the effect of the seed is negligible.
* If both the average gain and the average loss are zero, RSI is taken as 50.
* No signal is given until there are at least 20 closes (which also covers the
  15 closes the RSI needs).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ASHR"
BAND_WINDOW = 20
BAND_STDS = 2.0
RSI_LENGTH = 14
RSI_ENTRY = 30.0
POSITION = 1.0


def wilder_rsi(close: pd.Series) -> float:
    """RSI of the last close, with Wilder smoothing over the whole series."""
    changes = close.diff().iloc[1:]
    gains = changes.clip(lower=0.0).to_numpy()
    losses = (-changes).clip(lower=0.0).to_numpy()
    avg_gain = float(gains[:RSI_LENGTH].mean())
    avg_loss = float(losses[:RSI_LENGTH].mean())
    for gain, loss in zip(gains[RSI_LENGTH:], losses[RSI_LENGTH:]):
        avg_gain = ((RSI_LENGTH - 1) * avg_gain + float(gain)) / RSI_LENGTH
        avg_loss = ((RSI_LENGTH - 1) * avg_loss + float(loss)) / RSI_LENGTH
    if avg_loss == 0.0:
        return 50.0 if avg_gain == 0.0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


class Strategy(BaseStrategy):
    universe = ["ASHR"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        if len(close) < max(BAND_WINDOW, RSI_LENGTH + 1):
            return None

        window = close.iloc[-BAND_WINDOW:]
        today = float(close.iloc[-1])
        middle = float(window.mean())
        lower = middle - BAND_STDS * float(window.std(ddof=0))

        if ctx.holdings.get(TICKER, 0.0) != 0.0:
            return {TICKER: 0.0} if today >= middle else None

        if today < lower and wilder_rsi(close) < RSI_ENTRY:
            return {TICKER: POSITION}
        return None
