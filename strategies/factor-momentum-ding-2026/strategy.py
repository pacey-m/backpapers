"""Cross-sectional factor momentum with ETF factor proxies.

Paper: Ding, M. (2026), "Factor Momentum Crashes: The Left Tail of
Cross-Sectional Factor Momentum and Its Cost-Adjusted Robustness", Zenodo.
doi:10.5281/zenodo.24842599

Rules (meta.json "rules"):
1. Define six factor proxies, each a daily long-short ETF return or a single
   ETF. MKT = SPY, with no risk-free rate subtracted. SMB = IWM minus IWB.
   HML = IWD minus IWF. RMW = QUAL minus SPY. MOM = MTUM minus SPY.
   LOWVOL = USMV minus SPY.
2. Take the last close of each month for every ETF. For each long-short
   factor, the monthly factor return is the long ETF's simple month-over-month
   return minus the short ETF's simple return. For MKT it is SPY's monthly
   return.
3. At each month-end t, compute each factor's 12-1 momentum score by
   compounding its monthly factor returns over months t-11 through t-1. These
   are the 11 months ending one month before the current month-end, so the
   most recent month is skipped: score = prod(1 + r_m) - 1. This needs 13
   month-end closes.
4. Rank the six factors by score. Go long the top three factors (sign +1) and
   short the bottom three (sign -1).
5. Each factor position has size 1/6. For a long-short factor A minus B with
   sign s, add +s/6 to ETF A's weight and -s/6 to ETF B's weight. For MKT with
   sign s, add +s/6 to SPY. Sum the contributions per ETF, so SPY can receive
   contributions from MKT, RMW, MOM and LOWVOL that partly cancel.
6. The resulting net ETF weights are the targets. Their gross exposure is at
   most 11/6, below 2. Any capital not used stays in cash earning nothing.
   Hold the positions until the next month-end rebalance.

Implementation notes
* Month-end prices are the last close of each calendar month in the window;
  the decision date's close is the current month-end (m=0). This also covers
  the engine's forced first decision, which is not a month-end.
* Monthly returns are computed from consecutive month-end closes. The score
  compounds the returns ending at m=-1 ... m=-11 (the return ending at m=0 is
  skipped), which needs 13 month-end closes. With fewer, or any NaN, all
  weights are zero.
* Ties in the ranking are broken by the factor order MKT, SMB, HML, RMW, MOM,
  LOWVOL (earlier factor ranks higher).
* lookback = 320 sessions (about 15 months) always holds at least 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# (name, long ETF, short ETF or None)
FACTORS = [
    ("MKT", "SPY", None),
    ("SMB", "IWM", "IWB"),
    ("HML", "IWD", "IWF"),
    ("RMW", "QUAL", "SPY"),
    ("MOM", "MTUM", "SPY"),
    ("LOWVOL", "USMV", "SPY"),
]
SKIP_MONTHS = 1
SCORE_MONTHS = 11
N_MONTH_ENDS = SCORE_MONTHS + SKIP_MONTHS + 1  # 13
N_LONG = 3
SIZE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IWB", "IWD", "IWF", "QUAL", "MTUM", "USMV"]
    rebalance = "M"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        zero = {t: 0.0 for t in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        month_end = month_end.iloc[-N_MONTH_ENDS:]
        if len(month_end) < N_MONTH_ENDS or month_end.isna().any().any():
            return zero

        rets = month_end.pct_change().iloc[1:]       # 12 monthly returns, last ends at m=0
        window = rets.iloc[:-SKIP_MONTHS]            # returns ending at m=-11 .. m=-1

        scores = []
        for _, long_t, short_t in FACTORS:
            fr = window[long_t] if short_t is None else window[long_t] - window[short_t]
            scores.append(float((1.0 + fr).prod() - 1.0))

        order = sorted(range(len(FACTORS)), key=lambda i: (-scores[i], i))
        out = dict(zero)
        for rank, i in enumerate(order):
            sign = 1.0 if rank < N_LONG else -1.0
            _, long_t, short_t = FACTORS[i]
            out[long_t] += sign * SIZE
            if short_t is not None:
                out[short_t] -= sign * SIZE
        return {t: float(w) for t, w in out.items()}
