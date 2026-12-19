"""SuperMACD histogram ignition on S&P 500 stocks (long/short).

Paper: Chupp, R. (2026), "SuperMACD: Eliminating Oscillator Whipsaws via
Continuous Multi-Horizon Histogram Ignition", SSRN. doi:10.2139/ssrn.7798579

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, rebalanced daily (D). Use
   the available daily adjusted closes (up to about 700 sessions).
2. For each stock compute five MACD histograms on closes with (fast, slow) EMA
   pairs (4,10), (8,18), (12,26), (18,40), (24,52). Each MACD line is
   EMA(fast) - EMA(slow); the signal line is its 9-period EMA; the histogram is
   the MACD line minus the signal line. EMAs use span alpha = 2/(n+1) and are
   warmed up on all available history.
3. Ignition up: all five histograms are > 0 and each is greater than its value
   on the previous session. Ignition down: all five histograms are < 0 and each
   is lower than on the previous session.
4. Entry: go long a flat stock on ignition up; go short a flat stock on
   ignition down.
5. Exit: close a long when fewer than 3 of the 5 histograms are positive; close
   a short when fewer than 3 of the 5 histograms are negative. A long can be
   reversed to short only after being closed, and the entry condition is
   checked on the same day.
6. Weights: each open position gets weight +/-0.02 of NAV. If the sum of
   absolute weights exceeds 1.5, scale all weights proportionally down to a
   gross of 1.5. Unused capital stays in cash earning nothing.
7. Positions whose stock leaves the index are closed. Stocks with fewer than
   100 sessions of history are skipped.

Implementation notes
* lookback = 500 sessions: the index universe has price history from 2016, so
  the engine allows at most about 500 rows (rule 1 says "up to about 700";
  500 is the available history). EMAs use ewm(span=n, adjust=False) over the
  whole window; a stock's leading NaNs (recent listing) are skipped by ewm.
* The current side of each position is read from ctx.holdings (sign of the
  weight). A stock whose exit fires is flat and is checked for a new entry on
  the same day, so a long can turn short (and vice versa) in one step.
* A held stock whose signal cannot be computed (under 100 sessions of prices)
  keeps its side. Stocks that left the index are dropped from the book (the
  engine sells them).
* On days with no entry, no exit and no index removal, return None (positions
  are held and drift). On any change, the full book is re-sent with equal
  weights of +/-0.02 (or +/-1.5/n when n positions would exceed gross 1.5).
* Signals use daily closes only; ties/loop order are by sorted ticker.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [(4, 10), (8, 18), (12, 26), (18, 40), (24, 52)]
SIGNAL_SPAN = 9
MIN_HISTORY = 100
EXIT_MIN_AGREE = 3
POSITION_WEIGHT = 0.02
MAX_GROSS = 1.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < 2:
            return None
        closes = prices.astype(float)
        cols = closes.columns
        now_rows, prev_rows = [], []
        for fast, slow in PAIRS:
            macd = (closes.ewm(span=fast, adjust=False).mean()
                    - closes.ewm(span=slow, adjust=False).mean())
            hist = macd - macd.ewm(span=SIGNAL_SPAN, adjust=False).mean()
            now_rows.append(hist.iloc[-1].to_numpy())
            prev_rows.append(hist.iloc[-2].to_numpy())
        now = pd.DataFrame(now_rows, columns=cols)
        prev = pd.DataFrame(prev_rows, columns=cols)

        valid = (closes.notna().sum() >= MIN_HISTORY) & now.notna().all() & prev.notna().all()
        up = ((now > 0).all() & (now > prev).all()) & valid
        down = ((now < 0).all() & (now < prev).all()) & valid
        n_pos = (now > 0).sum()
        n_neg = (now < 0).sum()

        columns = set(cols)
        changed = any(t not in columns for t in ctx.holdings)
        sides: dict[str, int] = {}
        for t in sorted(columns):
            held = ctx.holdings.get(t, 0.0)
            side = 1 if held > 0 else (-1 if held < 0 else 0)
            if not bool(valid[t]):
                if side != 0:
                    sides[t] = side
                continue
            if side == 1 and n_pos[t] < EXIT_MIN_AGREE:
                side, changed = 0, True
            elif side == -1 and n_neg[t] < EXIT_MIN_AGREE:
                side, changed = 0, True
            if side == 0:
                if bool(up[t]):
                    side, changed = 1, True
                elif bool(down[t]):
                    side, changed = -1, True
            if side != 0:
                sides[t] = side

        if not changed:
            return None
        n = len(sides)
        w = POSITION_WEIGHT
        if n * w > MAX_GROSS:
            w = MAX_GROSS / n
        return {t: float(s * w) for t, s in sides.items()}
