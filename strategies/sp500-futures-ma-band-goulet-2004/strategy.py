"""S&P 500 futures: 200-day moving average with a 4% band.

Paper: Goulet, M. (2004), "Gauging the Success of Technical Trading Strategies in
the S&P 500 Index Futures Market", M.Sc. thesis, Université de Montréal
(Papyrus Institutional Repository). http://hdl.handle.net/1866/249

Rules (meta.json "rules"):
1. Trade only the S&P 500 index futures (ES=F). All signals use the continuous,
   roll-adjusted daily closing price series built from the contracts' returns.
2. Every session, compute the 200-session simple moving average of closes,
   including today's close. The fast average has length 1, so it is today's close
   itself. No delay filter and no fixed holding period are applied.
3. If today's close is strictly above 1.04 times the 200-session average, the
   target position is long.
4. If today's close is strictly below 0.96 times the 200-session average, the
   target position is short.
5. Otherwise (close within the 4% band) keep the previous position. Before the
   first signal in the available history the position is flat (our choice), and
   no signal exists until 200 closes are available.
6. A long position is a notional exposure of +100% of NAV and a short position
   -100% of NAV (our choice of size). Check the signal daily and trade at the
   next session's close only when the position changes; leave the holding
   untouched otherwise.

Implementation notes
* The previous position is replayed from all available history (expanding = True):
  it is the most recent long or short signal up to the decision date, or flat if
  there has been none.
* A trade is sent only when the sign of the replayed position differs from the
  sign of the position held. This also sets the position at the backtest's first
  decision. Otherwise the holding is left to drift.
* The signal compares the close with its own average, a ratio that does not
  depend on the scale of the back-adjusted series.
* lookback = 200 sessions is the least needed for the first average.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
SMA_SESSIONS = 200
UPPER_BAND = 1.04
LOWER_BAND = 0.96
EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "D"
    lookback = SMA_SESSIONS
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        sma = close.rolling(SMA_SESSIONS).mean()

        # Comparisons with a missing average are False, so those sessions give no signal.
        long_signal = (close > UPPER_BAND * sma).to_numpy()
        short_signal = (close < LOWER_BAND * sma).to_numpy()
        signal = np.where(long_signal, 1, np.where(short_signal, -1, 0))

        fired = signal[signal != 0]
        if fired.size == 0:
            return None
        target = int(fired[-1])

        held = ctx.holdings.get(TICKER, 0.0)
        if held * target > 0.0:
            return None
        return {TICKER: target * EXPOSURE}
