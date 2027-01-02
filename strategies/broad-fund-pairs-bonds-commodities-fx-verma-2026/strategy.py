"""Pairs trading broad bond, commodity and currency funds against their parts.

Paper: Verma, A. K. and Barkam, S. (2026), "The Cost of Waiting When Mean
Reversion Fails to Pay What Investors Capture after Execution and Costs",
arXiv:2612.49486. https://arxiv.org/abs/2612.49486

Rules (meta.json "rules"):
1. Trade 20 pairs, each a broad fund B and one of its parts P. Bonds: B = AGG
   with P = GOVT, SHY, IEI, IEF, TLH, TLT, MBB, LQD, IGSB, IGIB. Commodities:
   B = DBC with P = DBA, DBB, DBE, DBP, DBO. Currencies: B = UDN with P = FXE,
   FXY, FXB, FXC, FXF.
2. For each pair and each calendar year, the hedge slope h is the slope of an OLS
   regression (with intercept) of P's daily simple returns on B's daily simple
   returns over the two preceding calendar years. It is re-estimated each
   January. A pair whose h is zero or negative opens no trade that year. A dollar
   of the pair is split into h/(1+h) dollars of B and 1/(1+h) dollars of P, on
   opposite sides.
3. The gap on day t is g_t = (h*(ln B_t - ln BIL_t) - (ln P_t - ln BIL_t)) /
   (1+h), using adjusted closes. The score is z_t = (g_t - mean) / standard
   deviation, both taken over the 60 sessions before day t (day t excluded,
   sample standard deviation), all computed with the same h.
4. A pair opens no new trade during a calendar year if either of its funds had a
   median daily value traded (close times volume) below 100,000 US dollars in the
   preceding calendar year.
5. When a pair is flat and z_t > 2, short B with weight h/(1+h) and buy P with
   weight 1/(1+h) of the pair's capital. When z_t < -2, buy B and short P in the
   same amounts. The decision is made at the close of day t and executed at the
   next session's close. Each pair holds at most one position at a time.
6. While a position is open, compute the gap and score with the h of its signal
   day. A position opened on z > 2 gets its exit signal on the first later close
   with z <= 0, and one opened on z < -2 on the first later close with z >= 0. It
   is then closed at the next session's close. There is no stop-loss, time limit
   or year-end closing, and no new trade is opened for that pair on the day of
   its exit signal.
7. Each pair receives 1/20 of NAV. Weights of a fund used by several pairs are
   added. Idle capital stays in cash. Targets are sent only on days when some
   pair opens or closes a position, otherwise the portfolio is left unchanged.

Implementation notes
* BIL is used only in the gap and is never traded.
* The netted holdings cannot be split back into pairs, so each pair's state is
  rebuilt on every call by running its entry/exit rules forward from the first
  session of 2017 (the first year with two full calendar years for the hedge).
  Positions open at the start of the backtest therefore carry in.
* A pair gets no signal on a day if B, P or BIL is missing on that day or in the
  60 sessions before it, or if the standard deviation is zero. An open position
  then stays as it is.
* With nothing held (the first decision), the full target is sent even if no
  pair changed state on that day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = (
    [("AGG", part) for part in ("GOVT", "SHY", "IEI", "IEF", "TLH", "TLT", "MBB", "LQD", "IGSB", "IGIB")]
    + [("DBC", part) for part in ("DBA", "DBB", "DBE", "DBP", "DBO")]
    + [("UDN", part) for part in ("FXE", "FXY", "FXB", "FXC", "FXF")]
)
BILL = "BIL"
FIRST_YEAR = 2017
HEDGE_YEARS = 2
WINDOW = 60
ENTRY_Z = 2.0
MIN_VALUE_TRADED = 100_000.0
PAIR_CAPITAL = 1.0 / len(PAIRS)


def hedge_slopes(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """OLS slope (with intercept) of each column of y on the same column of x; NaN unless positive."""
    valid = np.isfinite(x) & np.isfinite(y)
    count = np.maximum(valid.sum(axis=0), 1)
    x0 = np.where(valid, x, 0.0)
    y0 = np.where(valid, y, 0.0)
    dx = np.where(valid, x0 - x0.sum(axis=0) / count, 0.0)
    dy = np.where(valid, y0 - y0.sum(axis=0) / count, 0.0)
    variance = (dx * dx).sum(axis=0)
    slope = (dx * dy).sum(axis=0) / np.where(variance > 0.0, variance, np.nan)
    return np.where(slope > 0.0, slope, np.nan)


class Strategy(BaseStrategy):
    universe = [
        "AGG", "GOVT", "SHY", "IEI", "IEF", "TLH", "TLT", "MBB", "LQD", "IGSB", "IGIB",
        "DBC", "DBA", "DBB", "DBE", "DBP", "DBO",
        "UDN", "FXE", "FXY", "FXB", "FXC", "FXF",
        "BIL",
    ]
    rebalance = "D"
    lookback = 700
    expanding = True
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        broad = [b for b, _ in PAIRS]
        part = [p for _, p in PAIRS]
        years = prices.index.year.to_numpy()
        rows, count = len(years), len(PAIRS)

        log_prices = np.log(prices)
        relative = log_prices.sub(log_prices[BILL], axis=0)
        x_broad = relative[broad].to_numpy()
        x_part = relative[part].to_numpy()
        returns = prices.pct_change()
        r_broad = returns[broad].to_numpy()
        r_part = returns[part].to_numpy()
        value_traded = (ctx.bars["volume"] * prices).groupby(years).median()

        slopes: dict[int, np.ndarray] = {}
        scores: dict[int, np.ndarray] = {}
        entry_score = np.full((rows, count), np.nan)
        for year in range(FIRST_YEAR, int(years[-1]) + 1):
            hedge_rows = (years >= year - HEDGE_YEARS) & (years < year)
            h = hedge_slopes(r_broad[hedge_rows], r_part[hedge_rows])

            # Scores with this year's h, from its first session on (an open trade keeps them).
            first = int(np.searchsorted(years, year))
            start = max(first - WINDOW, 0)
            gap = pd.DataFrame((h * x_broad[start:] - x_part[start:]) / (1.0 + h))
            past = gap.rolling(WINDOW)
            mean = past.mean().shift(1)
            std = past.std().shift(1)
            score = np.full((rows, count), np.nan)
            score[start:] = ((gap - mean) / std.where(std > 0.0)).to_numpy()

            last_year = value_traded.reindex([year - 1]).iloc[0]
            liquid = (last_year[broad].to_numpy() >= MIN_VALUE_TRADED) & (
                last_year[part].to_numpy() >= MIN_VALUE_TRADED
            )
            in_year = years == year
            entry_score[in_year] = np.where(liquid, score[in_year], np.nan)
            slopes[year] = h
            scores[year] = score

        target: dict[str, float] = {}
        changed = False
        first_row = int(np.searchsorted(years, FIRST_YEAR))
        for j, (b, p) in enumerate(PAIRS):
            row = first_row
            while True:
                signals = np.flatnonzero(np.abs(entry_score[row:, j]) > ENTRY_Z)
                if signals.size == 0:
                    break
                entry = row + int(signals[0])
                # Direction of the B leg: short when the gap is high, long when it is low.
                side = -1.0 if entry_score[entry, j] > 0.0 else 1.0
                year = int(years[entry])
                later = scores[year][entry + 1:, j]
                exits = np.flatnonzero(side * later >= 0.0)
                if exits.size == 0:
                    h = float(slopes[year][j])
                    target[b] = target.get(b, 0.0) + side * PAIR_CAPITAL * h / (1.0 + h)
                    target[p] = target.get(p, 0.0) - side * PAIR_CAPITAL / (1.0 + h)
                    changed = changed or entry == rows - 1
                    break
                exit_row = entry + 1 + int(exits[0])
                changed = changed or exit_row == rows - 1
                row = exit_row + 1

        if not changed and ctx.holdings:
            return None
        return target
