"""Systematic averaging down into S&P 500 drawdown stocks.

Paper: Asthana, S. (2026), "Systematic Investment Averaging Strategy for Loss
Recovery in Concentrated Equity Positions", International Journal of Innovative
Science and Research Technology 11(2), 1479-1487. doi:10.38124/ijisrt/26feb698

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point in time). Decide on
   the last session of each month; trades execute at the next session's close.
2. Initial lot L = 2% of NAV. Monthly SIP lot = L/15 (about 0.133% of NAV).
   The coder keeps per-stock state: shares bought as weight-units, total cost,
   average cost (total cost / total units), months held.
3. Entry: a stock not currently held is a candidate if its month-end close is
   at most 80% of its highest close over the previous 252 sessions (a drawdown
   of 20% or more). It needs at least 252 sessions of history. Rank candidates
   by deepest drawdown and open positions in that order, up to a maximum of 25
   simultaneous positions. Buy the initial lot L at the next close and record
   the entry price as the cost basis.
4. Monthly averaging: at each later month-end, for each held stock whose close
   is at or below its average cost, buy an additional lot L/15 (units = lot /
   current price) and update total cost and average cost. Weights are measured
   at cost, so the held weight is the sum of lots; do not rescale for price
   drift.
5. Exit: at a month-end where a held stock's close is above its average cost,
   sell the whole position. Also sell the whole position after 12 month-ends
   held (time stop), and when the stock leaves the S&P 500 or has no price on
   the decision date.
6. If a stock above its average cost has had no SIP buy, it is simply sold
   under the exit rule. Do not re-enter a stock in the month it was sold.
7. Target weight of each held stock = units held multiplied by the current
   close, as a fraction of NAV at decision time, capped at 5% per stock. The
   rest of the capital is cash earning nothing. Long only.

Implementation notes
* No state is kept between calls (the engine forbids it). The per-stock state
  is rebuilt on every call from ctx.entry_date / ctx.entry_price and the price
  window: units = L / entry price, cost = L; then at every month-end after the
  entry session and before t whose close is at or below the running average
  cost, one SIP lot is added (units += (L/15) / that close, cost += L/15).
  The bookkeeping assumes each SIP lot was bought in full at the decision
  close (rule 4's "units = lot / current price"); the engine's fill is at the
  next close.
* Months held = month-ends in the window after the entry session, including t.
  The time stop sells at the 12th. A position whose entry precedes the window
  (impossible under the time stop) is sold.
* Rules 4 and 7 conflict on price drift. Simplest reading used: positions are
  never rescaled. A held stock with no action is kept untouched (None, so it
  drifts with its price, which is units x current close / NAV, rule 7); an SIP
  buy sets the weight to the current holding + L/15, capped at 5%.
* Candidates exclude stocks held at the decision, so a stock sold this month
  is never re-entered in the same month. Exits free slots for new entries in
  the same decision. Ties in drawdown are broken by ticker.
* "Previous 252 sessions" = the 252 closes before t (t excluded); all 252
  and t's close must be priced.
* lookback = 320 sessions covers the 253 rows of the entry signal and the
  roughly 12 months of history needed to rebuild a position's cost.
* At the forced first decision (not a month-end) the latest close stands in
  for the month-end close; nothing is held then.
* Returns None when nothing is traded.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

INITIAL_LOT = 0.02
SIP_LOT = INITIAL_LOT / 15.0
DRAWDOWN_RATIO = 0.80
HIGH_WINDOW = 252
MAX_POSITIONS = 25
MAX_WEIGHT = 0.05
TIME_STOP_MONTHS = 12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        idx = prices.index
        t = idx[-1]
        periods = pd.Series(idx.to_period("M"))
        month_ends = idx[(periods != periods.shift(-1)).to_numpy()]
        close = prices.iloc[-1]

        out: dict[str, float | None] = {}
        kept = 0
        for tk in sorted(ctx.holdings):
            if tk not in prices.columns:
                continue  # left the index: the engine sells it
            w = float(ctx.holdings[tk])
            c = float(close[tk])
            entered = ctx.entry_date.get(tk)
            p0 = ctx.entry_price.get(tk)
            if (math.isnan(c) or entered is None or p0 is None
                    or not (float(p0) > 0.0) or entered < idx[0]):
                out[tk] = 0.0
                continue
            units = INITIAL_LOT / float(p0)
            cost = INITIAL_LOT
            series = prices[tk]
            for d in month_ends:
                if d <= entered or d >= t:
                    continue
                px = float(series.loc[d])
                if math.isnan(px) or px <= 0.0:
                    continue
                if px <= cost / units:
                    units += SIP_LOT / px
                    cost += SIP_LOT
            months_held = int(((month_ends > entered) & (month_ends <= t)).sum())
            avg_cost = cost / units
            if months_held >= TIME_STOP_MONTHS or c > avg_cost:
                out[tk] = 0.0
            else:
                out[tk] = float(min(w + SIP_LOT, MAX_WEIGHT))
                kept += 1

        slots = MAX_POSITIONS - kept
        if slots > 0 and len(prices) >= HIGH_WINDOW + 1:
            past = prices.iloc[-(HIGH_WINDOW + 1):-1]
            full = past.notna().all() & close.notna()
            high = past.max()
            ratio = close / high
            ok = full & (high > 0.0) & (ratio <= DRAWDOWN_RATIO)
            cands = [tk for tk in prices.columns[ok.to_numpy()] if tk not in ctx.holdings]
            ranked = sorted(cands, key=lambda tk: (float(ratio[tk]), tk))
            for tk in ranked[:slots]:
                out[tk] = INITIAL_LOT

        trades = {tk: v for tk, v in out.items()
                  if not (tk in ctx.holdings and v is not None
                          and abs(v - float(ctx.holdings[tk])) < 1e-12)}
        if not trades:
            return None
        result: dict[str, float | None] = {
            tk: None for tk in ctx.holdings if tk in prices.columns
        }
        result.update(trades)
        return result
