"""Foreign industry returns predict US sector returns (foreign-information lead-lag).

Paper: Huang, X. (2015), "Thinking Outside the Borders: Investors' Underreaction
to Foreign Operations Information", Review of Financial Studies.
doi:10.1093/rfs/hhv039

Rules (meta.json "rules"):
1. Pairs: XLE-IXC, XLV-IXJ, XLK-IXN, XLF-IXG, XLI-EXI, XLB-MXI, XLP-KXI,
   XLY-RXI, XLU-JXI. The global ETFs are signal-only and always get weight 0.
2. At each month-end, compute for each pair the 21-session return of the global
   ETF (rg) and of the US SPDR (ru), both ending on the decision date.
3. Foreign-information proxy = 2*rg - ru. This assumes the global ETF is about
   half US, so it strips the US part out.
4. Rank the nine sectors by this proxy. Go long the top 3 sector SPDRs at +1/3
   each and short the bottom 3 at -1/3 each. The other 3 get 0. Gross exposure
   is 2 and net exposure is 0.
5. Hold until the next month-end rebalance.

Implementation notes
* The 21-session return is close[t] / close[t-21] - 1, so 22 rows are needed;
  lookback = 30 leaves a margin.
* If any of the 18 ETFs lacks a usable price on the decision date or 21
  sessions earlier, the strategy returns None and keeps the previous weights
  (per the extraction notes).
* Ties in the proxy are broken deterministically by the US ticker name.
* The engine's forced first decision (not a month-end) uses the same rule on
  the latest 21 sessions.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = {
    "XLE": "IXC",
    "XLV": "IXJ",
    "XLK": "IXN",
    "XLF": "IXG",
    "XLI": "EXI",
    "XLB": "MXI",
    "XLP": "KXI",
    "XLY": "RXI",
    "XLU": "JXI",
}
WINDOW = 21
N_SIDE = 3
LEG_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = [
        "XLE", "XLV", "XLK", "XLF", "XLI", "XLB", "XLP", "XLY", "XLU",
        "IXC", "IXJ", "IXN", "IXG", "EXI", "MXI", "KXI", "RXI", "JXI",
    ]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1:
            return None
        now = prices.iloc[-1]
        then = prices.iloc[-1 - WINDOW]

        proxy: dict[str, float] = {}
        for us, glob in PAIRS.items():
            vals = [float(now[us]), float(then[us]), float(now[glob]), float(then[glob])]
            if any((not math.isfinite(v)) or v <= 0.0 for v in vals):
                return None  # missing data: hold previous weights
            ru = vals[0] / vals[1] - 1.0
            rg = vals[2] / vals[3] - 1.0
            proxy[us] = 2.0 * rg - ru

        ranked = sorted(proxy, key=lambda t: (-proxy[t], t))
        longs = set(ranked[:N_SIDE])
        shorts = set(ranked[-N_SIDE:])

        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = LEG_WEIGHT
        for t in shorts:
            out[t] = -LEG_WEIGHT
        return out
