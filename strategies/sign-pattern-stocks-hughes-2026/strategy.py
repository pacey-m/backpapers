"""Sign-pattern matching long-short in S&P 500 stocks.

Paper: Hughes, T. B. (2026), "A sharp memory threshold for adapting to unknown
signal strength in predictable returns", Zenodo (preprint).
doi:10.5281/zenodo.25626928

Rules (meta.json "rules"):
1. Decide on the last session of each week. Let t be the decision date. The
   candidates are the S&P 500 members on that date that have a close on t.
2. For each stock, take daily close-to-close returns for the last 500 sessions
   ending at t (at most 501 closes; use fewer if less history is available). A
   return exists only if the closes on both that session and the one before it
   are present; do not forward-fill gaps.
3. Turn each existing return into a sign: +1 if the return is strictly positive,
   -1 if it is zero or negative. Missing returns have no sign.
4. A stock is eligible only if it has at least 250 signs in the window and the
   signs for sessions t-2, t-1 and t all exist. Those three signs, in order,
   form its current pattern (one of 8 possible).
5. Find the past matches: every session i in the window, with i no later than
   t-2, whose signs at i-2, i-1 and i exist, lie inside the window and equal the
   current pattern, and whose sign at i+2 also exists. The sign at i+1 is
   skipped (one-day gap), so only information known at t is used.
6. Let n be the number of matches and U the sum of the signs at i+2 over those
   matches. The stock's score is z = U / sqrt(n). A stock with n < 10 is not
   eligible.
7. Rank the eligible stocks by z, breaking ties by ticker in alphabetical order.
   Let k be one tenth of the number of eligible stocks, rounded down.
8. Go long the k stocks with the highest z at +1/k each (+100% of NAV in total)
   and short the k stocks with the lowest z at -1/k each (-100% of NAV in
   total). All other stocks get zero weight.
9. If fewer than 100 stocks are eligible, hold no positions. Positions are kept
   until the next weekly decision, when the whole portfolio is re-formed.

Implementation notes
* Rule 7 is read as one ranking in ascending order of (z, ticker): the shorts
  are its first k names and the longs its last k. So among tied scores the
  alphabetically earlier ticker ranks lower.
* z is rounded to 12 decimals before ranking, so that mathematically equal
  scores tie despite floating-point error.
* Weights are +/-(1 - 1e-9)/k, so that rounding cannot push gross exposure
  above 2.
* lookback = 501 closes gives at most 500 returns.
* The engine's one forced initial decision is not a week-end; the same rules
  are applied to it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_WINDOW = 500
MIN_SIGNS = 250
MIN_MATCHES = 10
MIN_ELIGIBLE = 100
BASKET_DIVISOR = 10
GROSS_SHRINK = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = RETURN_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-(RETURN_WINDOW + 1):].to_numpy(dtype=float)
        returns = close[1:] / close[:-1] - 1.0
        if len(returns) < MIN_SIGNS:
            return {}

        exists = np.isfinite(returns)
        up = exists & (returns > 0.0)

        # Row j holds the pattern ending at return i = j + 2, coded 0..7.
        code = 4 * up[:-2].astype(int) + 2 * up[1:-1].astype(int) + up[2:].astype(int)
        code_exists = exists[:-2] & exists[1:-1] & exists[2:]

        # Past matches: i from 2 to t-2, each followed by the sign at i+2.
        match = code_exists[:-2] & (code[:-2] == code[-1]) & exists[4:]
        following = np.where(up[4:], 1, -1)
        n = match.sum(axis=0)
        u = np.where(match, following, 0).sum(axis=0)

        eligible = (
            (exists.sum(axis=0) >= MIN_SIGNS)
            & code_exists[-1]
            & (n >= MIN_MATCHES)
        )
        if int(eligible.sum()) < MIN_ELIGIBLE:
            return {}

        z = np.round(u[eligible] / np.sqrt(n[eligible]), 12)
        ranked = sorted(zip(z.tolist(), prices.columns[eligible]))
        k = len(ranked) // BASKET_DIVISOR
        size = GROSS_SHRINK / k

        target = {ticker: -size for _, ticker in ranked[:k]}
        target.update({ticker: size for _, ticker in ranked[-k:]})
        return target
