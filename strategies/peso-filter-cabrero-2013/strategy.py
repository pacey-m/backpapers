"""Mexican peso futures 0.5% filter rule.

Paper: Hernández Trillo, F., Cermeño, R. and Cabrero, R. (2013), "Eficiencia en
el Mercado Accionario: Nueva Evidencia para el Caso Mexicano", Revista Mexicana
de Economía y Finanzas 8(1), 53-74. doi:10.21919/remef.v8i1.41

Rules (meta.json "rules"):
1. Trade only the Mexican peso future 6M=F (US dollars per peso, back-adjusted
   front contract). Decide at every daily close, using ratios of settlement
   prices.
2. Initially the strategy is out of the market. It tracks the lowest close seen
   so far. The first time a close is at least 0.5% above that trough
   (close >= trough * 1.005), go long and start tracking the peak from that
   close. No sell signal applies before this first buy.
3. While long, the peak is the highest close since the buy signal. When a close
   is at least 0.5% below that peak (close <= peak * 0.995), reverse to a short
   position and start tracking the trough from that close.
4. While short, the trough is the lowest close since the sell signal. When a
   close is at least 0.5% above that trough (close >= trough * 1.005), reverse
   to a long position and start tracking the peak from that close.
5. The target weight is +1.0 (notional 100% of NAV) when long, -1.0 when short
   and 0 only before the first buy signal (position size is our choice). The
   position is held until the opposite signal.

Implementation notes
* The position is path-dependent, so each decision replays the state machine over
  every close known so far (expanding = True), skipping NaNs. It starts flat,
  with the first available close as the trough.
* The running peak or trough is updated with today's close before the threshold
  is tested, so there is at most one state change per session.
* The current state is returned as the target weight every day, which resets the
  notional to 100% of NAV.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "6M=F"
FILTER = 0.005
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["6M=F"]
    rebalance = "D"
    lookback = 2
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna().to_numpy().tolist()
        if not closes:
            return {TICKER: 0.0}

        state = 0  # 0 = out of the market, 1 = long, -1 = short
        extreme = closes[0]  # trough while flat or short, peak while long
        for close in closes[1:]:
            if state == 1:
                extreme = max(extreme, close)
                if close <= extreme * (1.0 - FILTER):
                    state = -1
                    extreme = close
            else:
                extreme = min(extreme, close)
                if close >= extreme * (1.0 + FILTER):
                    state = 1
                    extreme = close

        return {TICKER: state * POSITION}
