"""Turn-of-the-month effect on bond, commodity and currency futures.

Paper: Lobão, J. (2018), "Are African Stock Markets Inefficient? New Evidence on
Seasonal Anomalies", Scientific Annals of Economics and Business 65(3),
283-301. doi:10.2478/saeb-2018-0023. The paper studies African stock indices
only; applying its window to these futures is an extension.

Rules (meta.json "rules"):
1. Trade eight futures: ZN=F, ZB=F, GC=F, CL=F, HG=F, ZC=F, 6E=F and 6J=F (our
   choice of markets; the paper studies only African stock indices).
2. The turn-of-the-month window is four sessions: the last NYSE session of a
   calendar month and the first three NYSE sessions of the following month. The
   strategy aims to earn the close-to-close returns of exactly these four
   sessions.
3. Go long during the window. Orders fill at the next session's close, so decide
   the entry at the close of the third-to-last session of the month (filled at
   the second-to-last session's close). Decide the exit at the close of the
   second session of the new month (filled at the third session's close).
4. While in the window, each of the eight futures has a weight of +12.5% of NAV,
   100% gross notional in total (our choice). The weights are set at entry and
   left unchanged until exit (our choice).
5. Outside the window all weights are zero and no short positions are taken. The
   strategy is therefore out of the market about 80% of the time.

Implementation notes
* With L the last session of a month and N1, N2 the first sessions of the next:
  enter on the decision at L-2, keep positions (return None) at L-1, L and N1,
  and set all weights to zero at N2.
* The position of a date within its month comes from ctx.sessions_left_in_month
  and ctx.session_of_month, which follow the NYSE schedule.
* A market with no price on the entry date gets zero weight for that window; its
  slice is not redistributed.
* If a decision falls at L-1, L or N1 with no position held (the first decision
  of the backtest), the positions are entered then.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.125
ENTRY_SESSIONS_LEFT = 2  # L-2: third-to-last session of the month
EXIT_SESSION = 2         # N2: second session of the month


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ZB=F", "GC=F", "CL=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        entry_day = ctx.sessions_left_in_month == ENTRY_SESSIONS_LEFT
        later_in_window = (
            ctx.sessions_left_in_month < ENTRY_SESSIONS_LEFT
            or ctx.session_of_month < EXIT_SESSION
        )

        if entry_day or (later_in_window and not ctx.holdings):
            close = prices.iloc[-1]
            return {t: (SLICE if pd.notna(close[t]) else 0.0) for t in self.universe}

        if later_in_window or not ctx.holdings:
            return None

        return {t: 0.0 for t in self.universe}
