"""Singapore lead-lag in Southeast Asian markets.

Paper: Hsieh, H.-C. (2014), "The causal relationships between stock returns,
trading volume, and volatility: Empirical evidence from Asian listed real estate
companies", International Journal of Managerial Finance.
doi:10.1108/ijmf-10-2013-0103

Rules (meta.json "rules"):
1. Decide on the last trading session of each week.
2. Signal: the return of EWS over the last 5 sessions, computed as its adjusted
   close on the decision date divided by its adjusted close 5 sessions earlier,
   minus 1.
3. If the signal is positive, hold +1/3 of NAV in each of EWM, THD and EIDO.
4. If the signal is negative, hold -1/3 of NAV (short) in each of EWM, THD and
   EIDO.
5. If the signal is exactly zero, or any required price is missing, hold no
   positions.
6. EWS is used only as a signal and always has weight 0.
7. Positions are held until the next weekly decision. Gross exposure is 100% of
   NAV when invested. The rule is expected to be short roughly 45% of the time.

Implementation notes
* "Required price" is read as EWS's two closes used by the signal and the
  decision-date close of each of EWM, THD and EIDO. If any is missing, all
  weights are 0.
* Target weights are returned at every weekly decision, so positions are reset
  to +/-1/3 each week even when the sign is unchanged.
* The engine's one forced initial decision, two sessions before OOS_START, need
  not be a week-end; the same rule is applied there.
* lookback = 6 sessions: the decision date's close and the one 5 sessions earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_TICKER = "EWS"
FOLLOWERS = ["EWM", "THD", "EIDO"]
SIGNAL_SESSIONS = 5
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["EWS", "EWM", "THD", "EIDO"]
    rebalance = "W"
    lookback = SIGNAL_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < SIGNAL_SESSIONS + 1:
            return flat

        end = prices[SIGNAL_TICKER].iloc[-1]
        start = prices[SIGNAL_TICKER].iloc[-(SIGNAL_SESSIONS + 1)]
        if pd.isna(end) or pd.isna(start) or prices[FOLLOWERS].iloc[-1].isna().any():
            return flat

        signal = float(end / start - 1.0)
        if signal > 0.0:
            position = SLICE
        elif signal < 0.0:
            position = -SLICE
        else:
            return flat

        return {t: (position if t in FOLLOWERS else 0.0) for t in self.universe}
