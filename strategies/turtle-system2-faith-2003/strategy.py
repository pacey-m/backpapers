"""Turtle Trading, System 2.

Source: Curtis M. Faith (2003), "The Original Turtle Trading Rules".

Rules (meta.json "rules"):
1. The system runs separately on sixteen futures: S&P 500, Nasdaq-100, 10- and 30-year
   Treasuries, crude oil, natural gas, gold, silver, copper, corn, soybeans, wheat, euro, yen,
   pound and Australian dollar.
2. N is Wilder's 20-day average of the absolute daily change in the close.
3. Go long when the close is above the highest of the previous 55 closes, and short when it is
   below the lowest.
4. Add one unit for every half N the price moves in the trade's favour, up to four units, moving
   the stop to two N from the last unit.
5. Leave when the close passes the previous 20-day extreme the other way, or reaches the stop.
6. Each market has one sixteenth of the capital, and one unit risks 1% of that slice per N.
   Total exposure is scaled down to 190% if it is higher.
7. Trade when any position is entered, left or changes in size by more than 20%, and on the last
   session of each week. The trade history is recomputed from the last 260 closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY, EXIT, N_DAYS = 55, 20, 20
STOP, ADD, MAX_UNITS = 2.0, 0.5, 4
RISK = 0.01
MAX_GROSS = 1.9


def units(c: np.ndarray) -> tuple[int, float]:
    """(units held, long positive and short negative; N as a fraction of the price) after the last close."""
    tr = np.abs(np.diff(c, prepend=c[0]))
    n = np.zeros(len(c))
    n[N_DAYS] = tr[1: N_DAYS + 1].mean()
    for i in range(N_DAYS + 1, len(c)):
        n[i] = (n[i - 1] * (N_DAYS - 1) + tr[i]) / N_DAYS
    pos, last, stop = 0, 0.0, 0.0
    for i in range(ENTRY, len(c)):
        way = int(np.sign(pos))
        if pos:
            past = c[i - EXIT: i]
            left = c[i] < past.min() if way > 0 else c[i] > past.max()
            if left or (c[i] - stop) * way <= 0:
                pos = 0
            else:
                while abs(pos) < MAX_UNITS and (c[i] - last) * way >= ADD * n[i]:
                    pos, last = pos + way, last + way * ADD * n[i]
                    stop = last - way * STOP * n[i]
        else:
            past = c[i - ENTRY: i]
            way = 1 if c[i] > past.max() else -1 if c[i] < past.min() else 0
            if way:
                pos, last, stop = way, c[i], c[i] - way * STOP * n[i]
    return pos, n[-1] / c[-1]


class Strategy(BaseStrategy):
    universe = ['ES=F', 'NQ=F', 'ZN=F', 'ZB=F', 'CL=F', 'NG=F', 'GC=F', 'SI=F', 'HG=F', 'ZC=F', 'ZS=F', 'ZW=F', '6E=F', '6J=F', '6B=F', '6A=F']
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        size = {}
        for t in self.universe:
            u, n = units(prices[t].to_numpy())
            size[t] = u * RISK / max(n, 0.0005) / len(self.universe)
        gross = sum(abs(x) for x in size.values())
        target = {t: x * min(1.0, MAX_GROSS / gross) if gross else 0.0 for t, x in size.items()}
        # Trade when a market is entered, left or clearly resized (a unit added), and once a week.
        moved = any(abs(x - ctx.holdings.get(t, 0.0)) > 0.2 * max(abs(x), abs(ctx.holdings.get(t, 0.0)))
                    for t, x in target.items())
        return target if moved or ctx.is_week_end else None
