"""Buffered cross-sectional momentum long-short (low turnover).

Paper: Randive, P. (2026), "From Close to Open: Execution Timing and Turnover
in a Machine Learning Backtest of Indian Equities", Zenodo.
doi:10.5281/zenodo.25118384

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Decide
   every session (D).
2. Signal: momentum = close[t-21] / close[t-252] - 1 (12-1 month, skipping the
   latest month). Drop stocks with missing prices in that window.
3. Rank all eligible stocks by signal each day; compute percentile rank
   (0 = weakest, 1 = strongest).
4. Long book: a stock enters if its percentile is >= 0.90. An existing long
   stays while its percentile is >= 0.70, and is dropped below that.
5. Short book: a stock enters if its percentile is <= 0.10. An existing short
   stays while its percentile is <= 0.30, and is dropped above that.
6. Existing positions are taken from the previous day's target weights. A stock
   that has left the index or has no price is dropped. A stock on one side
   whose percentile crosses to the entry zone of the other side switches sides.
7. Weights: long names equal-weighted to total +1.0 and short names
   equal-weighted to total -1.0 (gross 2, net about 0). If either side has no
   names, hold nothing on that side.
8. No cash interest or hedge is modelled. Trades execute at the next close per
   engine convention.

Implementation notes
* The strategy keeps no state. The previous day's targets are read from
  ctx.holdings: a decision at t-1 fills at the close of t, so the holdings at
  the decision on t are the previous day's targets (after price drift). A
  positive weight counts as an existing long and a negative weight as an
  existing short. On the first decision nothing is held, so only names in the
  entry zones (top and bottom decile) are bought.
* Row -1 of ``prices`` is t, so close[t-21] is row -22 and close[t-252] is row
  -253. A stock is eligible only if it has a positive price on every row of
  that 253-row window (at least 252 sessions of history, no gaps).
* Percentile = rank / (N - 1), with ranks 0..N-1 over the N eligible stocks.
  Ties are broken by ticker (alphabetical) so the result is deterministic.
  With fewer than 2 eligible stocks nothing is held.
* A held name that is no longer eligible (it left the index, or it lacks a
  price in the window) is given no weight, so it is closed.
* Each side is reset to equal weights on every session, as rule 7 states. This
  includes the small trades that undo price drift.
* Each weight is scaled by (1 - 1e-12) so that floating-point rounding cannot
  push gross exposure above 2.0. The effect is negligible.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21              # close[t-21]
LOOK = 252             # close[t-252]
LONG_ENTRY = 0.90
LONG_EXIT = 0.70
SHORT_ENTRY = 0.10
SHORT_EXIT = 0.30
SIDE_GROSS = 1.0
EPS = 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LOOK + 1:
            return {}
        window = prices.iloc[-(LOOK + 1):]
        eligible = (window.notna().all() & (window > 0).all())
        cols = sorted(c for c in window.columns[eligible.to_numpy()])
        if len(cols) < 2:
            return {}

        win = window[cols]
        mom = (win.iloc[-(SKIP + 1)] / win.iloc[0] - 1.0).sort_index()
        n = len(mom)
        pct = (mom.rank(method="first") - 1.0) / (n - 1)

        longs: list[str] = []
        shorts: list[str] = []
        for ticker in pct.index:
            p = float(pct[ticker])
            held = float(ctx.holdings.get(ticker, 0.0))
            if p >= LONG_ENTRY or (held > 0 and p >= LONG_EXIT):
                longs.append(ticker)
            elif p <= SHORT_ENTRY or (held < 0 and p <= SHORT_EXIT):
                shorts.append(ticker)

        out: dict[str, float] = {}
        if longs:
            w = SIDE_GROSS / len(longs) * (1.0 - EPS)
            for t in longs:
                out[t] = float(w)
        if shorts:
            w = -SIDE_GROSS / len(shorts) * (1.0 - EPS)
            for t in shorts:
                out[t] = float(w)
        return out
