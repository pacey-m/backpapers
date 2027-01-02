"""Turn-of-the-month switching in international country ETFs.

Paper: Chen, H., Shin, S. H. and Sun, X. (2015), "Return-enhancing strategies
with international ETFs: Exploiting the turn-of-the-month effect", Financial
Services Review 24, 271-288. doi:10.61190/fsr.v31i3.3338

Rules (meta.json "rules"):
1. Nine iShares country ETFs are traded: EWA, EWZ, EWC, EWQ, EWG, EWH, EWJ, EWD
   and EWU. Each runs the same switching rule, and the nine are combined with an
   equal 1/9 of NAV each (our choice).
2. The turn-of-the-month window is four trading sessions: the last session of a
   month and the first three sessions of the following month. The returns to be
   earned are those of these four sessions, measured close to close.
3. On each decision date t, let s be the next NYSE session (when the order
   fills). If s is the second-to-last or last session of its month, or the first
   or second session of its month, the target is 1/9 of NAV in each of the nine
   ETFs and nothing in BIL. The ETFs are thus bought at the close of the
   second-to-last session of the month.
4. In all other cases the target is 100% of NAV in BIL (standing for the paper's
   T-bills) and nothing in the country ETFs. The ETFs are thus sold at the close
   of the third session of the new month. No short positions, leverage, filters
   or stops are used.
5. A session's position within its month is counted on the scheduled NYSE
   trading calendar, which is known in advance. Orders are sent only when the
   target switches between the ETFs and BIL; on other days nothing changes (our
   choice).

Implementation notes
* The position of s in its month comes from the engine's Context, which counts
  on the published NYSE schedule, so no calendar is rebuilt here and no future
  price rows are used. With t's counts:
  - s is the last or second-to-last session of its month, or the first session
    of the next month, when at most 2 sessions follow t in t's month;
  - s is the second session of its month when t is the first session.
  (If t is the last session of its month, s is the first of the next one, which
  the first condition covers.)
* So the switch into the ETFs is decided on the third-to-last session, and the
  switch back to BIL on the second session of the month.
* The held state is read from ctx.holdings. None is returned when the held
  tickers are already those of the target, so weights drift between switches.
  The first decision, with nothing held, sets the target for the current state.
* The rule uses no prices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["EWA", "EWZ", "EWC", "EWQ", "EWG", "EWH", "EWJ", "EWD", "EWU"]
CASH_ETF = "BIL"
ETF_WEIGHT = 1.0 / len(ETFS)
MAX_SESSIONS_LEFT = 2  # s is in the last two sessions of a month, or opens the next


class Strategy(BaseStrategy):
    universe = ETFS + [CASH_ETF]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        in_window = (
            ctx.sessions_left_in_month <= MAX_SESSIONS_LEFT
            or ctx.session_of_month == 1
        )
        wanted = set(ETFS) if in_window else {CASH_ETF}
        if set(ctx.holdings) == wanted:
            return None
        if in_window:
            return {t: (0.0 if t == CASH_ETF else ETF_WEIGHT) for t in self.universe}
        return {t: (1.0 if t == CASH_ETF else 0.0) for t in self.universe}
