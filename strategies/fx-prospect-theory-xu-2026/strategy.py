"""Currency prospect-theory value long-short (G10).

Paper: Xu, Q. L., Kozhan, R. and Taylor, M. (2026), "Prospect Theory and
Currency Returns: Empirical Evidence", Journal of Financial and Quantitative
Analysis. doi:10.1017/s0022109026103469

Rules (meta.json "rules"):
1. Universe: nine foreign currencies against USD: EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK. For EUR_USD, GBP_USD, AUD_USD and NZD_USD, the dollar value of
   one unit of foreign currency is the pair price. For USD_JPY, USD_CHF,
   USD_CAD, USD_NOK and USD_SEK, it is 1 / pair price.
2. Month-end prices: on each rebalance date (last forex session of the month),
   take each currency's dollar value at the last session of each calendar
   month. The current rebalance date counts as the latest month-end.
3. Monthly spot returns: compute the simple returns r = S_t / S_{t-1} - 1
   between consecutive month-ends. Use the most recent K = 30 monthly returns
   (31 month-end prices) for each currency.
4. Value function: v(x) = x^0.88 if x >= 0, and v(x) = -2.25 * (-x)^0.88 if
   x < 0. Returns are in decimals.
5. Probability weighting: w+(p) = p^0.61 / (p^0.61 + (1-p)^0.61)^(1/0.61) for
   gains, and w-(p) = p^0.69 / (p^0.69 + (1-p)^0.69)^(1/0.69) for losses, with
   w(0) = 0.
6. Decision weights: each of the K returns has probability 1/K. Split the
   returns into m losses (r < 0) and n gains (r >= 0), with K = m + n. Sort the
   losses from most negative to least negative. The i-th most negative loss
   (i = 1..m) gets weight w-(i/K) - w-((i-1)/K). Sort the gains from largest to
   smallest. The i-th largest gain (i = 1..n) gets weight
   w+(i/K) - w+((i-1)/K).
7. Prospect-theory value TK of a currency = sum over all K returns of decision
   weight times v(return).
8. Sort: rank the nine currencies by TK. Go long the 3 currencies with the
   lowest TK. Go short the 3 currencies with the highest TK. The middle 3 get
   zero weight.
9. Sizing: each long currency gets +1/6 of NAV and each short currency -1/6 of
   NAV, for a gross exposure of 1.0. For an X_USD pair, the pair weight equals
   the currency weight. For a USD_X pair, the pair weight is the negative of
   the currency weight.
10. Hold the positions until the next month-end, then recompute TK and
    rebalance. Positions earn or pay the engine's rollover.

Implementation notes
* Month-ends are the last row of each calendar month in the window; the
  decision date's row is the latest "month-end" (this also covers the engine's
  forced first decision, which is not a month-end).
* lookback = 700 weekdays (about 32 months), enough for 31 month-end prices.
  If fewer than 31 month-end prices (or any NaN) are available, no positions
  are held ({}).
* Zero returns are treated as gains (v(0) = 0). Ties in TK are broken by the
  order of the universe list (stable sort): the first three after an ascending
  stable sort are long, the last three short.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

K = 30
ALPHA = 0.88
LAMBDA = 2.25
GAMMA = 0.61  # gains
DELTA = 0.69  # losses
N_SIDE = 3
LEG_WEIGHT = 1.0 / 6.0

USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]


def _pw(p: float, g: float) -> float:
    if p <= 0.0:
        return 0.0
    return p ** g / (p ** g + (1.0 - p) ** g) ** (1.0 / g)


def _tk(returns: np.ndarray) -> float:
    k = len(returns)
    losses = np.sort(returns[returns < 0])            # most negative first
    gains = np.sort(returns[returns >= 0])[::-1]      # largest first
    total = 0.0
    for i, x in enumerate(losses, start=1):
        dw = _pw(i / k, DELTA) - _pw((i - 1) / k, DELTA)
        total += dw * (-LAMBDA * (-float(x)) ** ALPHA)
    for i, x in enumerate(gains, start=1):
        dw = _pw(i / k, GAMMA) - _pw((i - 1) / k, GAMMA)
        total += dw * float(x) ** ALPHA
    return total


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < K + 1:
            return {}
        month_end = month_end.iloc[-(K + 1):]
        dollar_value = pd.concat(
            [month_end[USD_QUOTE], 1.0 / month_end[USD_BASE]], axis=1
        )[self.universe]
        rets = dollar_value.pct_change().iloc[1:]
        if rets.isna().to_numpy().any() or not np.isfinite(rets.to_numpy()).all():
            return {}

        tk = pd.Series({t: _tk(rets[t].to_numpy()) for t in self.universe})
        order = list(tk.sort_values(kind="stable").index)
        longs = order[:N_SIDE]
        shorts = order[-N_SIDE:]

        out: dict[str, float] = {}
        for t in self.universe:
            cw = LEG_WEIGHT if t in longs else (-LEG_WEIGHT if t in shorts else 0.0)
            out[t] = float(-cw if t in USD_BASE else cw)
        return out
