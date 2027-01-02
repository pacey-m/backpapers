"""MACD histogram turning points on S&P 500 stocks.

Paper: Chio, P. T. (2022), "A comparative study of the MACD-base trading
strategies: evidence from the US stock market". arXiv:2206.12282

Rules (meta.json "rules"):
1. Universe: on each session, the stocks that are S&P 500 members on that date
   and have a closing price that day. N is the number of such stocks.
2. For each stock, from its daily closes: the MACD line is the 12-day EMA minus
   the 26-day EMA, the signal line is the 9-day EMA of the MACD line, and the
   histogram H is the MACD line minus the signal line. Each EMA is recursive
   with smoothing factor 2/(n+1), started at the first available value (our
   choice). Histogram values are used only from the stock's 34th available close
   onward (our choice).
3. Buy signal on day t: H(t-2), H(t-1) and H(t) are all below zero, and H(t-1)
   is the lowest of the three.
4. Sell signal on day t: H(t-2), H(t-1) and H(t) are all above zero, and H(t-1)
   is the highest of the three.
5. A stock is held if its most recent signal up to and including day t was a
   buy, and not held if it was a sell or if it has had no signal yet. A repeated
   buy while already held, or a sell while not held, changes nothing. Signals
   from the price history before the backtest start count (our choice).
6. Each held stock gets a target weight of 1/N; the slots of stocks not held
   stay in cash. Weights are set again every session, so a stock that leaves the
   index is sold. The paper gives each stock its own equal starting capital and
   invests all of it on a buy; the combination into one portfolio with 1/N slots
   is our choice.
7. Long only, with no stop-loss or other filter. The signal is evaluated on each
   session's close and the trade is made at the next session's close (the paper
   trades after the signal day without naming the price; the close is our
   choice).

Implementation notes
* expanding = True: the EMAs and the latest signal use every close since the
  history begins.
* Missing closes are skipped: the EMAs do not update on them, and t-1 and t-2
  are the stock's previous sessions that have a close.
* "Lowest" and "highest" of the three include ties (<= and >=). All three values
  must be strictly below (above) zero, so a buy and a sell cannot both fire.
* The next-session execution of rule 7 is done by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_SPAN = 12
SLOW_SPAN = 26
SIGNAL_SPAN = 9
MIN_CLOSES = 34


def ema(values: pd.DataFrame, span: int) -> pd.DataFrame:
    """Recursive EMA started at the first value, skipping missing values."""
    return values.ewm(span=span, adjust=False, ignore_na=True).mean()


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = MIN_CLOSES + 2  # the first possible signal needs three histogram values
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        priced = prices.notna()
        macd = (ema(prices, FAST_SPAN) - ema(prices, SLOW_SPAN)).where(priced)
        hist = (macd - ema(macd, SIGNAL_SPAN)).where(priced & (priced.cumsum() >= MIN_CLOSES))

        # H at the stock's previous and second-previous available sessions.
        prev1 = hist.ffill().shift(1)
        prev2 = prev1.where(hist.notna()).ffill().shift(1)

        buy = (hist < 0) & (prev1 < 0) & (prev2 < 0) & (prev1 <= hist) & (prev1 <= prev2)
        sell = (hist > 0) & (prev1 > 0) & (prev2 > 0) & (prev1 >= hist) & (prev1 >= prev2)

        # 1 on a buy, 0 on a sell, NaN otherwise; the latest signal decides.
        latest = buy.astype(float).where(buy | sell).ffill().iloc[-1]

        priced_today = priced.iloc[-1]
        count = int(priced_today.sum())
        if count == 0:
            return {}
        held = latest[(latest == 1.0) & priced_today]
        return {ticker: 1.0 / count for ticker in held.index}
