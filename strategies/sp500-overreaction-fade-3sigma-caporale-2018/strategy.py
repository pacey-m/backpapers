"""S&P 500 stock 3-sigma overreaction fade.

Paper: Caporale, G. M. and Plastun, A. (2018), "On stock price overreactions:
frequency, seasonality and information content", Journal of Applied Economics.
doi:10.2139/ssrn.3198485

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (daily rebalance, decision
   at the close, execution at the next close).
2. For each stock compute daily simple returns. Over the previous 250 sessions
   (excluding today) compute the mean m and standard deviation s of daily
   returns. Require at least 200 valid returns.
3. Signal on date t: the stock is a long candidate if r_t < m - 3*s; a short
   candidate if r_t > m + 3*s.
4. Entry: open a position in each candidate not already held. Long candidates
   get a positive weight, short candidates a negative weight.
5. Exit: close each position after holding it for 2 sessions from entry (entry
   date counts as day 0, exit at the decision on day 2). Positions keep their
   entry signal; a new signal on a held stock does not extend the hold.
6. Sizing: equal weight per position of 1/N_target with
   N_target = max(number of currently held positions, 20), so each position is
   at most 5% of NAV. Gross exposure is capped at 1.0; scale all weights down
   proportionally if needed.
7. Cash earns nothing. If no stock is held, the portfolio is all cash.

Implementation notes
* The current positions and their direction come from ``ctx.holdings``; the
  holding period is ``ctx.sessions_held`` (0 on the entry session, which is the
  session the entry order executed). A position is closed at the first decision
  where it has been held for 2 or more sessions.
* "Not already held" means not in ``ctx.holdings`` at the decision, so a stock
  exiting today is not re-entered on the same decision even if it signals again.
* "Currently held positions" for N_target are the positions in the new target
  portfolio (kept positions plus new entries). Weights are recomputed every
  day, so kept positions are reset to 1/N_target with their original sign.
  Gross is then N/N_target <= 1; the proportional cap is applied anyway.
* Held stocks that left the index (not in today's columns) or have no price
  today are dropped; the engine sells stocks that left the index.
* Standard deviation uses ddof=1. Stocks with s = 0, too few returns or no
  return today get no signal.
* lookback = 260 sessions covers today's return plus the 250 before it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
MIN_OBS = 200
K_SIGMA = 3.0
HOLD_SESSIONS = 2
MIN_N_TARGET = 20
MAX_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = (prices / prices.shift(1) - 1.0).replace([np.inf, -np.inf], np.nan)
        today = rets.iloc[-1]
        hist = rets.iloc[-(WINDOW + 1):-1]
        count = hist.count()
        mean = hist.mean()
        std = hist.std(ddof=1)
        valid = (count >= MIN_OBS) & (std > 0) & today.notna()
        long_c = today.index[valid & (today < mean - K_SIGMA * std)]
        short_c = today.index[valid & (today > mean + K_SIGMA * std)]

        last = prices.iloc[-1]
        positions: dict[str, float] = {}
        for t in sorted(ctx.holdings):
            w = ctx.holdings[t]
            if t not in prices.columns or pd.isna(last[t]) or w == 0:
                continue
            if ctx.sessions_held(t, prices) >= HOLD_SESSIONS:
                continue
            positions[t] = 1.0 if w > 0 else -1.0

        for t in sorted(long_c):
            if t not in ctx.holdings:
                positions[t] = 1.0
        for t in sorted(short_c):
            if t not in ctx.holdings:
                positions[t] = -1.0

        n = len(positions)
        if n == 0:
            return {}
        w = 1.0 / max(n, MIN_N_TARGET)
        gross = n * w
        scale = min(1.0, MAX_GROSS / gross)
        return {t: float(sign * w * scale) for t, sign in positions.items()}
