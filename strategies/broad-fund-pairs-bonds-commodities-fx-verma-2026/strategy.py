"""Broad-versus-part pairs trading in bond, commodity and currency ETFs.

Paper: Verma, A. K. and Barkam, S. (2026), "The Cost of Waiting When Mean
Reversion Fails to Pay What Investors Capture after Execution and Costs",
arXiv:2612.49486.

Rules (meta.json "rules"):
1. Trade 20 pairs, each written (broad fund, part). Bonds: AGG with each of SHY,
   IEI, IEF, TLH, TLT, LQD, IGSB, IGIB, MBB and AGZ. Commodities: DBC with each
   of DBA, DBB, DBE, DBP and DBO. Currencies: UDN with each of FXE, FXY, FXB,
   FXC and FXF. The exact list of funds is our choice.
2. Hedge slope h for each pair: for signals in calendar year Y, take the ordinary
   least squares slope (with intercept) of the part's daily simple returns on the
   broad fund's daily simple returns over calendar years Y-2 and Y-1, using
   adjusted closes. It is re-estimated each January. If h is zero or negative, or
   fewer than 120 returns are available, the pair opens no new trade that year
   (our choice).
3. Gap with financing interest:
   g_t = (h * ln(P_broad,t) - ln(P_part,t)) / (1 + h) - ((h - 1) / (1 + h)) * C_t.
   C_t is the running sum of the daily T-bill interest, taken as the previous
   session's ^IRX close / 100 / 252 (the exact interest formula is our choice).
4. Score: z_t = (g_t - average) / standard deviation, where both statistics use
   the gap on the 60 sessions before t, excluding t. The whole window is computed
   with the same h. The sample standard deviation is used (our choice).
5. Entry, only when the pair is flat: if z_t < -2, buy the broad fund and short
   the part. If z_t > +2, short the broad fund and buy the part. The broad leg has
   size h/(1+h) of the pair's capital and the part leg 1/(1+h). The order executes
   at the next session's close.
6. Exit: a trade keeps the h of its signal day. A position bought at z < -2 is
   closed when z_t >= 0, and one sold at z > +2 is closed when z_t <= 0, with the
   score computed using that h. The order executes at the next close. There is no
   stop-loss, time limit or year-end close. An opposite entry signal on the exit
   day opens the reverse trade (our choice).
7. Sizing: each pair has a fixed 1/20 of NAV (equal split is our choice for this
   set of pairs). Its two legs have a total absolute weight of 1/20 while open and
   zero while flat. Add the legs of all pairs by ticker. ^IRX always has weight 0.
   Unused capital stays in cash.
8. Evaluate at every daily close. If no pair opens or closes a trade that day,
   return no change. Otherwise return the target weights of all open pairs (our
   choice).

Implementation notes
* No state is kept between calls. Each call replays every pair from flat over the
  last 250 sessions of the window. A pair's state is its side and the calendar
  year of its signal day, which fixes its h.
* A pair opens or closes today if its side after today differs from its side
  after the previous session. When nothing is held but the replay has open pairs
  (the first call), the current target weights are returned.
* lookback = 750 sessions (about three years). Where the window cuts off part of
  the two hedge years (older years seen in the replay), the regression uses the
  returns that are available, subject to the 120-return minimum.
* ^IRX is forward-filled. C_t starts at an arbitrary point in the window, since a
  constant shift does not change z.
* A pair has no score on a date unless both funds have that day's price and the
  60 before it; it then neither opens nor closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BOND_PARTS = ["SHY", "IEI", "IEF", "TLH", "TLT", "LQD", "IGSB", "IGIB", "MBB", "AGZ"]
COMMODITY_PARTS = ["DBA", "DBB", "DBE", "DBP", "DBO"]
CURRENCY_PARTS = ["FXE", "FXY", "FXB", "FXC", "FXF"]
PAIRS = (
    [("AGG", part) for part in BOND_PARTS]
    + [("DBC", part) for part in COMMODITY_PARTS]
    + [("UDN", part) for part in CURRENCY_PARTS]
)
RATE = "^IRX"

HEDGE_YEARS = 2
MIN_RETURNS = 120
SCORE_WINDOW = 60
ENTRY_Z = 2.0
PAIR_CAPITAL = 1.0 / 20.0
REPLAY = 250
DAYS_PER_YEAR = 252.0


def hedge_slopes(returns: pd.DataFrame, year: int) -> list[float]:
    """h of every pair for signals in ``year``; NaN if no new trade is allowed."""
    years = [year - k for k in range(1, HEDGE_YEARS + 1)]
    sample = returns.loc[returns.index.year.isin(years)]
    slopes = []
    for broad, part in PAIRS:
        both = sample[[broad, part]].dropna()
        slope = np.nan
        if len(both) >= MIN_RETURNS:
            variance = float(both[broad].var())
            if variance > 0.0:
                slope = float(both[broad].cov(both[part])) / variance
        slopes.append(slope if slope > 0.0 else np.nan)
    return slopes


def pair_scores(log_price: pd.DataFrame, interest: pd.Series, slopes: list[float]) -> np.ndarray:
    """z-scores (rows = sessions, columns = pairs), each window using one h."""
    gaps = {}
    for i, (broad, part) in enumerate(PAIRS):
        h = slopes[i]
        gaps[i] = (h * log_price[broad] - log_price[part]) / (1.0 + h) - (h - 1.0) / (1.0 + h) * interest
    gap = pd.DataFrame(gaps)
    past = gap.shift(1).rolling(SCORE_WINDOW)
    std = past.std()
    return ((gap - past.mean()) / std.where(std > 0.0)).to_numpy()


class Strategy(BaseStrategy):
    universe = ["AGG"] + BOND_PARTS + ["DBC"] + COMMODITY_PARTS + ["UDN"] + CURRENCY_PARTS + [RATE]
    rebalance = "D"
    lookback = 750

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        funds = prices.drop(columns=RATE)
        returns = funds.pct_change()
        daily_interest = prices[RATE].ffill().shift(1) / 100.0 / DAYS_PER_YEAR
        interest = daily_interest.fillna(0.0).cumsum()

        recent = funds.iloc[-(REPLAY + SCORE_WINDOW):]
        log_price = np.log(recent)
        recent_interest = interest.loc[recent.index]
        start = max(len(recent) - REPLAY, 0)
        years = [int(y) for y in recent.index.year]

        slopes: dict[int, list[float]] = {}
        scores: dict[int, np.ndarray] = {}
        for year in sorted(set(years[start:])):
            slopes[year] = hedge_slopes(returns, year)
            scores[year] = pair_scores(log_price, recent_interest, slopes[year])

        side = [0] * len(PAIRS)  # +1 = long broad, short part; -1 = the reverse
        signal_year = [0] * len(PAIRS)
        previous = list(side)
        for row in range(start, len(recent)):
            if row == len(recent) - 1:
                previous = list(side)
            year = years[row]
            for i in range(len(PAIRS)):
                closed = 0
                if side[i] != 0:
                    held_z = scores[signal_year[i]][row, i]
                    # Exit when z, with the entry h, reaches the average.
                    if not ((side[i] > 0 and held_z >= 0.0) or (side[i] < 0 and held_z <= 0.0)):
                        continue
                    closed = side[i]
                    side[i] = 0
                z = scores[year][row, i]
                signal = 1 if z < -ENTRY_Z else -1 if z > ENTRY_Z else 0
                # On an exit day only the opposite trade may open.
                if signal != 0 and signal != closed:
                    side[i] = signal
                    signal_year[i] = year

        if side == previous and (ctx.holdings or not any(side)):
            return None

        target = {ticker: 0.0 for ticker in self.universe}
        for i, (broad, part) in enumerate(PAIRS):
            if side[i] == 0:
                continue
            h = slopes[signal_year[i]][i]
            target[broad] += side[i] * PAIR_CAPITAL * h / (1.0 + h)
            target[part] -= side[i] * PAIR_CAPITAL / (1.0 + h)
        return {ticker: float(weight) for ticker, weight in target.items()}
