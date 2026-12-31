"""Same half-hour continuation in bond, commodity and currency ETFs (library extension).

Paper: Heston, S. L., Korajczyk, R. A. and Sadka, R. (2010), "Intraday Patterns
in the Cross-section of Stock Returns", The Journal of Finance 65(4), 1369-1407.
doi:10.1111/j.1540-6261.2010.01573.x
The paper tests only NYSE common stocks. Applying its sorting rule to these ETFs
is the library's own extension.

Rules (meta.json "rules"):
1. Universe (library extension, our choice): TLT, IEF, LQD, HYG, GLD, SLV, USO,
   UNG, DBA, DBB, UUP, FXE, FXY, FXB and FXA. The paper tests this signal only
   on NYSE common stocks, not on any of these assets.
2. Split each regular session into 13 half-hour intervals from 09:30 to 16:00 US
   Eastern, using 30-minute bars. The return of the first interval is its bar
   close divided by its bar open, minus 1, so the overnight move is excluded. The
   return of each later interval is its bar close divided by the previous bar's
   close, minus 1.
3. The signal for an interval on a given session is each ETF's return in the same
   clock-time interval on the previous trading session (a lag of 13 half-hours).
   An ETF with no data for that interval is left out. If the previous session did
   not include that interval (early close), stay flat for it (our choice).
4. Rank the available ETFs by the signal. Buy the top 10% and short the bottom
   10%, with the number per side equal to 10% of the available ETFs rounded to
   the nearest whole number, halves up, at least 1 (2 per side with all 15) (our
   choice of rounding). Weight equally within each side, with the long side
   totalling +100% of NAV and the short side -100% (our choice of leg size). All
   other ETFs have weight 0. Break ties by ticker in alphabetical order, and stay
   flat if fewer than 10 ETFs have a signal (both our choice).
5. Each portfolio is held for one half-hour interval only and then replaced. At
   10:00, 10:30, 11:00 and every 30 minutes up to 15:30, set the portfolio for
   the interval that starts at that time (orders fill one minute later). The
   portfolio for the 09:30-10:00 interval is set by the decision at the close of
   the preceding session, using that session's 09:30-10:00 returns, and fills at
   the next open.
6. Hold nothing overnight: one minute before the close (close-1), set all weights
   to 0, so the order fills at the close. The only later order is the one for the
   next session's first interval, which fills at the next open.

Implementation notes
* Bars are indexed by their END time. At clock time T the signal is the previous
  session's bar ending T+30 over its bar ending T. At the "close" decision it is
  the just-finished session's bar ending 10:00, close over open.
* Ties: ETFs are sorted ascending by (return, ticker). The shorts are the first k
  and the longs the last k.
* Every decision sends the full target vector, so unchanged names are traded back
  to their target weight.
* Early-close sessions (13:00): clock decisions from 13:00 onwards return None,
  so they cannot reopen positions or override the close decision. The sessions
  are identified from the NYSE calendar rules: the Friday after Thanksgiving,
  and 3 July and 24 December when they fall Monday to Thursday.
* With no previous session in the window, the portfolio is flat.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIDE_FRACTION = 0.10
LEG_SIZE = 1.0
MIN_AVAILABLE = 10
INTERVAL = pd.Timedelta(minutes=30)
FIRST_BAR_END = pd.Timedelta(hours=10)
EARLY_CLOSE_HOUR = 13
CLOSE_MINUS_ONE_MINUTE = 59


def _is_early_close(day: pd.Timestamp) -> bool:
    """True on the regular NYSE 13:00 early-close sessions."""
    if day.month == 11:
        return day.day_of_week == 4 and 23 <= day.day <= 29
    if (day.month, day.day) in ((7, 3), (12, 24)):
        return day.day_of_week <= 3
    return False


class Strategy(BaseStrategy):
    universe = [
        "TLT", "IEF", "LQD", "HYG", "GLD", "SLV", "USO", "UNG",
        "DBA", "DBB", "UUP", "FXE", "FXY", "FXB", "FXA",
    ]
    rebalance = "I"
    decision_times = [
        "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00",
        "13:30", "14:00", "14:30", "15:00", "15:30", "close-1", "close",
    ]
    bar = "30Min"
    fields = ["open", "close"]
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        time = ctx.time
        session = time.normalize()

        if ctx.is_close:
            # Portfolio for the next session's 09:30-10:00 interval.
            end = session + FIRST_BAR_END
            base = prices["open"].reindex([end]).iloc[0]
            last = prices["close"].reindex([end]).iloc[0]
            return self._portfolio(last, base)

        if time.minute == CLOSE_MINUS_ONE_MINUTE:
            return self._flat()

        if _is_early_close(session) and time.hour >= EARLY_CLOSE_HOUR:
            return None

        days = prices.index.normalize()
        earlier = days[days < session]
        if len(earlier) == 0:
            return self._flat()

        # Same clock-time interval on the previous session.
        start = earlier.max() + (time - session)
        bars = prices["close"].reindex([start, start + INTERVAL])
        return self._portfolio(bars.iloc[1], bars.iloc[0])

    def _flat(self) -> dict[str, float]:
        return {t: 0.0 for t in self.universe}

    def _portfolio(self, last: pd.Series, base: pd.Series) -> dict[str, float]:
        """Long the best and short the worst ETFs by ``last / base - 1``."""
        signal = last / base - 1.0
        ordered = sorted(
            (float(signal[t]), t) for t in self.universe if math.isfinite(signal[t])
        )
        target = self._flat()
        if len(ordered) < MIN_AVAILABLE:
            return target

        per_side = max(1, int(math.floor(SIDE_FRACTION * len(ordered) + 0.5)))
        for _, ticker in ordered[:per_side]:
            target[ticker] = -LEG_SIZE / per_side
        for _, ticker in ordered[-per_side:]:
            target[ticker] = LEG_SIZE / per_side
        return target
