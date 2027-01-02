"""Credit-surge signal for sector ETFs and investment-grade bonds.

Paper: Ramanathan, A. (2026), "From Descriptive Atlas to Tradeable Signal: An
Out-of-Sample Test of the Multi-Asset Conditional Exceedance Framework as a
Portfolio Tilt Strategy", Zenodo. doi:10.5281/zenodo.20807268

Rules (meta.json "rules"):
1. JNK and HYG are used only as signals (weight always 0). XLY, XLI, XLP and LQD
   are traded, long only. The rule is evaluated at every session's close and
   trades at the next session's close.
2. On each session, compute for JNK and for HYG the trailing 5-session log return
   of the adjusted close, ln(P_t / P_{t-5}).
3. Each ETF's threshold for calendar year Y is the 95th percentile (our choice) of
   all its 5-session log returns from the start of the data (2015) through the
   last session of year Y-1. It stays fixed during year Y. If fewer than 500 such
   returns exist, there is no signal in that year.
4. The credit surge is on when, on the same session, JNK's and HYG's 5-session log
   returns are both above their own thresholds.
5. A new signal occurs on the first session of each unbroken run of surge days
   (surge on that session, not on the previous one). It opens a position that
   lasts 63 sessions (our choice): the position is on at decision date t if a new
   signal occurred on any of the last 63 sessions, including t. A new signal
   during an open position restarts the 63 sessions. The surge ending does not
   close the position, and positions do not stack.
6. While the position is on, one pool of 100% of NAV is split equally (our
   choice): 25% each in XLY, XLI, XLP and LQD. Otherwise all weights are 0 (cash).
   The book is expected to be in cash roughly half of the time (our rough
   estimate, not a figure from the paper).

Implementation notes
* expanding = True: the thresholds use every return since the data begins.
* Whether the position is on is recomputed from the price history at each
  decision, so no state is kept.
* The 25% weights are set when the position opens. While it stays on and all four
  ETFs are held, nothing is traded (None), so the weights drift with prices and a
  restarting signal does not rebalance them.
* Percentiles use linear interpolation. "Above" means strictly greater.
* Sessions in a year without a threshold are not surge days.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNALS = ["JNK", "HYG"]
TRADED = ["XLY", "XLI", "XLP", "LQD"]
HORIZON = 5
QUANTILE = 0.95
MIN_RETURNS = 500
HOLD_SESSIONS = 63
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["JNK", "HYG", "XLY", "XLI", "XLP", "LQD"]
    rebalance = "D"
    lookback = MIN_RETURNS + HORIZON
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not self._position_on(prices[SIGNALS]):
            return {t: 0.0 for t in self.universe}
        if all(t in ctx.holdings for t in TRADED):
            return None
        return {t: (SLICE if t in TRADED else 0.0) for t in self.universe}

    def _position_on(self, signals: pd.DataFrame) -> bool:
        returns = np.log(signals / signals.shift(HORIZON))
        years = returns.index.year
        # One extra session, to know whether the oldest of the 63 started a run.
        recent = returns.iloc[-(HOLD_SESSIONS + 1):]
        surge = np.zeros(len(recent), dtype=bool)
        for year in recent.index.year.unique():
            past = returns.loc[years < year]
            if past.count().min() < MIN_RETURNS:
                continue
            threshold = past.quantile(QUANTILE)
            in_year = np.asarray(recent.index.year == year)
            surge[in_year] = (recent.loc[in_year] > threshold).all(axis=1).to_numpy()
        previous = np.concatenate(([False], surge[:-1]))
        new_signal = surge & ~previous
        return bool(new_signal[-HOLD_SESSIONS:].any())
