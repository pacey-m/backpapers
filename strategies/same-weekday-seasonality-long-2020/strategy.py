"""Cross-sectional same-weekday seasonality (ETF proxy of a crypto study).

Paper: Long, H., Zaremba, A., Demir, E., Szczygielski, J. J. and Vasenin, M.
(2020), "Seasonality in the Cross-Section of Cryptocurrency Returns",
Finance Research Letters. doi:10.1016/j.frl.2020.101566

Rules (meta.json "rules"):
1. Universe: the 20 ETFs listed in instruments. On each rebalance date, an ETF
   is eligible only if it has a valid close on the decision date and at least
   26 return observations for the target weekday in the lookback window
   (defined below).
2. Daily returns are simple close-to-close returns of adjusted closes between
   consecutive available sessions. Each return is labelled with the date of its
   ending session, so a Monday return includes the weekend.
3. Rebalance every session (D). Let t be the decision date, the last date in
   the history. Because trades execute at the next session's close, the weights
   chosen at t earn the return of the session two business days after t.
   Define the target weekday as the weekday of t + 2 business days (Monday to
   Friday calendar, ignoring exchange holidays). For example, a Thursday
   decision targets Monday and a Friday decision targets Tuesday.
4. Signal: for each eligible ETF, average its daily returns whose date falls in
   the 52-week window (dated after t minus 364 calendar days and on or before t)
   and whose weekday equals the target weekday. This gives roughly 52
   observations, fewer around holidays.
5. Sort eligible ETFs by this same-weekday average. Let n = floor(number of
   eligible ETFs / 5), which is 4 when all 20 are eligible. Break ties by ticker
   in alphabetical order.
6. Long leg: the n ETFs with the highest same-weekday average, each weighted
   +1/n, so the leg totals +100% of NAV.
7. Short leg: the n ETFs with the lowest same-weekday average, each weighted
   -1/n, so the leg totals -100% of NAV.
8. All other ETFs get weight 0. The portfolio is dollar-neutral with gross
   exposure of 200% of NAV, and the unused cash (100% of NAV) earns the T-bill
   rate.
9. If fewer than 5 ETFs are eligible, hold no positions (all weights 0).

Implementation notes
* Target weekday: np.busday_offset(t, 2, roll="forward") with the default
  Mon-Fri weekmask and no holidays, then its weekday.
* Returns are computed per ticker on its available (non-NaN) closes, so a
  return always links two consecutive available closes (rule 2); NaN or
  non-finite returns are dropped. The engine's data has no gaps, so this is the
  same as a plain session-to-session return.
* Ranking is one list ordered by average descending, ties broken
  alphabetically; the long leg is its first n names and the short leg its last
  n. The legs cannot overlap because n <= N/5.
* A numerical guard rescales weights if floating-point rounding pushes gross
  exposure above 2.0; it never binds in exact arithmetic.
* lookback = 300 sessions covers the 364-day window (about 251 sessions) plus
  the close before its first return.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_DAYS = 364
MIN_OBS = 26
N_GROUPS = 5
BUSINESS_DAYS_AHEAD = 2
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY",
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWZ", "EWH", "EWY", "EWT", "EWS", "EWW",
    ]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {tic: 0.0 for tic in self.universe}

        t = prices.index[-1]
        target = np.busday_offset(np.datetime64(t.date()), BUSINESS_DAYS_AHEAD, roll="forward")
        target_weekday = pd.Timestamp(target).weekday()
        start = t - pd.Timedelta(days=WINDOW_DAYS)

        means: dict[str, float] = {}
        for tic in self.universe:
            if tic not in prices.columns or pd.isna(prices[tic].iloc[-1]):
                continue
            close = prices[tic].dropna()
            rets = (close / close.shift(1) - 1.0).replace([np.inf, -np.inf], np.nan).dropna()
            idx = rets.index
            mask = (idx > start) & (idx <= t) & (np.asarray(idx.day_of_week) == target_weekday)
            sample = rets[mask]
            if len(sample) >= MIN_OBS:
                avg = float(sample.mean())
                if np.isfinite(avg):
                    means[tic] = avg

        n = len(means) // N_GROUPS
        if n == 0:
            return out

        ranked = sorted(means, key=lambda k: (-means[k], k))
        for tic in ranked[:n]:
            out[tic] = 1.0 / n
        for tic in ranked[-n:]:
            out[tic] = -1.0 / n

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {tic: float(w * scale) for tic, w in out.items()}
        return {tic: float(w) for tic, w in out.items()}
