"""Mean reversion on a cointegrated four-currency basket.

Paper: Sharma, Y. (2017), "Using Macroeconomic Forecasts to Improve Mean
Reverting Trading Strategies". arXiv:1705.08022

Rules (meta.json "rules"):
1. Every weekday, build four price series in US dollars per unit of foreign
   currency: A = AUD_USD, N = NZD_USD, C = 1 / USD_CAD and J = 1 / USD_JPY.
2. The basket value (spread) on each day is S = A - 0.52*N - 1.1*C - 13.66*J.
   These are the paper's hedge ratios, held fixed and never re-estimated.
3. Take the mean m and the sample standard deviation s of S over all weekdays
   from 2008-01-01 to 2014-06-30, the paper's data period (our choice of
   window). Keep both constant, and compute z = (S - m) / s for every day.
4. Set the position p by replaying the z series day by day from 2008-01-01,
   starting flat (our choice), up to the decision date. Go long the basket
   (p = +1) when z < -1 and hold until z > 0. Go short (p = -1) when z > 1 and
   hold until z < 0. An exit and an opposite entry can happen on the same day;
   otherwise keep the previous position.
5. Size each leg by its hedge ratio times its current dollar price, divided by
   the gross value G = A + 0.52*N + 1.1*C + 13.66*J. The weights are
   AUD_USD = p*A/G, NZD_USD = -p*0.52*N/G, USD_CAD = +p*1.1*C/G and
   USD_JPY = +p*13.66*J/G (the last two signs are flipped because those pairs
   are quoted with the dollar as base). Gross exposure is 100% of NAV when a
   position is open and zero when flat. Recompute the weights every day with
   that day's prices.

Implementation notes
* The strategy uses all history (expanding = True). Missing rates are
  forward-filled and days before all four series exist are dropped.
* If the prices do not reach back to early January 2008, an error is raised:
  m, s and the replay are never computed from a truncated window.
* m and s use the sample standard deviation (ddof = 1). All inequalities are
  strict. The exit check comes before the entry check on each day.
* The position is replayed from the prices on every call, so no state is kept.
  Target weights are returned on every decision day, zeros when flat.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE_NZD = 0.52
HEDGE_CAD = 1.1
HEDGE_JPY = 13.66
ENTRY_Z = 1.0
EXIT_Z = 0.0
START = pd.Timestamp("2008-01-01")
ESTIMATION_END = pd.Timestamp("2014-06-30")
LATEST_FIRST_DATE = pd.Timestamp("2008-01-07")


def replay_position(z_scores: list[float]) -> int:
    """Position (+1 long, -1 short, 0 flat) after replaying z from a flat start."""
    position = 0
    for z in z_scores:
        if (position == 1 and z > EXIT_Z) or (position == -1 and z < EXIT_Z):
            position = 0
        if position == 0:
            if z < -ENTRY_Z:
                position = 1
            elif z > ENTRY_Z:
                position = -1
    return position


class Strategy(BaseStrategy):
    universe = ["AUD_USD", "NZD_USD", "USD_CAD", "USD_JPY"]
    rebalance = "D"
    lookback = 2600  # weekdays: the first decision needs history back to 2008-01-01
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices[self.universe].ffill().dropna()
        if filled.empty or filled.index[0] > LATEST_FIRST_DATE:
            raise ValueError("prices do not reach back to early January 2008")
        history = filled.loc[START:]

        aud = history["AUD_USD"]
        nzd = history["NZD_USD"]
        cad = 1.0 / history["USD_CAD"]
        jpy = 1.0 / history["USD_JPY"]
        spread = aud - HEDGE_NZD * nzd - HEDGE_CAD * cad - HEDGE_JPY * jpy

        sample = spread.loc[START:ESTIMATION_END]
        z_scores = (spread - sample.mean()) / sample.std(ddof=1)
        position = replay_position(z_scores.tolist())
        if position == 0:
            return {ticker: 0.0 for ticker in self.universe}

        a = float(aud.iloc[-1])
        n = HEDGE_NZD * float(nzd.iloc[-1])
        c = HEDGE_CAD * float(cad.iloc[-1])
        j = HEDGE_JPY * float(jpy.iloc[-1])
        gross = a + n + c + j
        return {
            "AUD_USD": position * a / gross,
            "NZD_USD": -position * n / gross,
            "USD_CAD": position * c / gross,
            "USD_JPY": position * j / gross,
        }
