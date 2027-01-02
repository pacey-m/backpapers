"""MACD confirmation of RSI oversold and overbought on S&P 500 stocks.

Paper: Chio, P. T. (2022), "A comparative study of the MACD-base trading
strategies: evidence from the US stock market". arXiv:2206.12282

Rules (meta.json "rules"):
1. Universe: the members of the S&P 500 on each decision date. Each member has an
   equal slice of 1/N of NAV, where N is the number of members on that date (our
   choice of slice weighting, standing in for one separate account per stock). A
   slice is either fully in its stock or in cash, and there are no short
   positions.
2. MACD for each stock, on daily closes: the 12-session exponential moving average
   minus the 26-session exponential moving average, each with smoothing factor
   2/(n+1). The signal line is the 9-session exponential moving average of the
   MACD.
3. RSI for each stock: 14-session RSI with Wilder smoothing. The first average
   gain and average loss are simple means of the first 14 daily changes;
   afterwards each is (13 times the previous average plus today's gain or loss)
   divided by 14. RSI = 100 - 100/(1 + average gain / average loss).
4. Buy signal on day t: MACD(t) is above the signal line(t), and the RSI was at or
   below 35 on at least one of the six sessions t-5 to t (our reading of the
   six-day condition).
5. Sell signal on day t: MACD(t) is below the signal line(t), and the RSI was at
   or above 70 on at least one of the six sessions t-5 to t (our reading of the
   six-day condition).
6. Position: a stock is held from a buy signal until the next sell signal. Further
   buy signals while held, and sell signals while not held, do nothing. There is
   no stop-loss, profit target or time limit. The state of each stock follows from
   its latest signal in the available price history; with no signal yet it stays
   in cash. A stock that leaves the index is sold (our choice).
7. Signals are evaluated at each daily close and trades are made at the next
   session's close. Target weights are reset to the equal slices whenever the set
   of held stocks changes; on other days nothing is traded (our choice).

Implementation notes
* expanding = True: every call sees all prices since the history begins, so each
  stock's state is derived afresh from its latest buy or sell signal.
* Indicators use each stock's own non-missing closes: missing values are moved to
  the top of its column, so "sessions" means sessions on which it has a close.
* Exponential averages use adjust=False (seeded with the first value). No signal
  is given before a stock has 35 closes.
* RSI is computed as 100 * gain / (gain + loss), which equals the formula in rule
  3 and gives 100 when the average loss is 0. It is 50 when both averages are 0.
* N is the number of columns with a close on the decision date.
* The set of stocks to hold is compared with ctx.holdings: if they are the same,
  nothing is traded. A held stock that left the index makes the sets differ.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_SPAN = 12
SLOW_SPAN = 26
SIGNAL_SPAN = 9
RSI_LENGTH = 14
RSI_LOW = 35.0
RSI_HIGH = 70.0
RSI_WINDOW = 6       # sessions t-5 to t
MIN_CLOSES = 35


def _ema(table: pd.DataFrame, span: int) -> pd.DataFrame:
    return table.ewm(span=span, adjust=False).mean()


def _wilder(moves: pd.DataFrame) -> np.ndarray:
    """Wilder average, seeded with the simple mean of the first RSI_LENGTH moves."""
    count = moves.notna().cumsum()
    seeded = moves.where(count > RSI_LENGTH).mask(count == RSI_LENGTH, moves.cumsum() / RSI_LENGTH)
    return seeded.ewm(alpha=1.0 / RSI_LENGTH, adjust=False).mean().to_numpy()


def _recently(flag: np.ndarray) -> np.ndarray:
    """True where ``flag`` was True on at least one of the last RSI_WINDOW rows."""
    out = flag.copy()
    for lag in range(1, RSI_WINDOW):
        out[lag:] |= flag[:-lag]
    return out


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = MIN_CLOSES
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        members = prices.loc[:, prices.iloc[-1].notna()]
        if members.shape[1] == 0:
            return None

        # Stable sort on "has a close": gaps move to the top, closes stay in order.
        raw = members.to_numpy(dtype=float)
        order = np.argsort(~np.isnan(raw), axis=0, kind="stable")
        closes = np.take_along_axis(raw, order, axis=0)
        table = pd.DataFrame(closes)

        macd = _ema(table, FAST_SPAN) - _ema(table, SLOW_SPAN)
        spread = (macd - _ema(macd, SIGNAL_SPAN)).to_numpy()

        change = table.diff()
        gain = _wilder(change.clip(lower=0.0))
        loss = _wilder((-change).clip(lower=0.0))
        total = gain + loss
        with np.errstate(divide="ignore", invalid="ignore"):
            rsi = np.where(total == 0.0, 50.0, 100.0 * gain / total)

        ready = np.cumsum(~np.isnan(closes), axis=0) >= MIN_CLOSES
        buy = ready & (spread > 0.0) & _recently(rsi <= RSI_LOW)
        sell = ready & (spread < 0.0) & _recently(rsi >= RSI_HIGH)

        # Held if the latest buy signal is more recent than the latest sell signal.
        row = np.arange(len(closes))[:, None]
        last_buy = np.where(buy, row, -1).max(axis=0)
        last_sell = np.where(sell, row, -1).max(axis=0)
        held = members.columns[last_buy > last_sell]

        if set(held) == set(ctx.holdings):
            return None
        slice_weight = 1.0 / members.shape[1]
        return {ticker: slice_weight for ticker in held}
