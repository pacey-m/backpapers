"""Low-risk anomaly in bond ETFs: long low-volatility, short high-volatility.

Paper: Leote de Carvalho, R., Dugnolle, P., Lu, X. L. and Moulin, P. (2014),
"Low-Risk Anomalies in Global Fixed Income: Evidence from Major Broad Markets",
The Journal of Fixed Income 23(4), 51-70. doi:10.3905/jfi.2014.23.4.051

Rules (meta.json "rules"):
1. Decision at each month-end close, using the daily adjusted closes of the 10 ETFs.
2. Risk measure: standard deviation of daily returns over the last 252 sessions
   for each ETF. Skip the ETF if it has fewer than 252 sessions of history.
3. Rank the ETFs by this volatility. The 3 lowest-volatility ETFs form the long
   leg and the 3 highest form the short leg.
4. Within each leg, weight the ETFs proportionally to 1/volatility, with the
   weights summing to 1 within the leg.
5. The short leg gets a gross exposure of 0.5. The long leg gets a gross exposure
   of 0.5 * (mean volatility of the short ETFs / mean volatility of the long
   ETFs), capped at 1.5, so the legs carry roughly equal risk.
6. If total gross exposure exceeds 2, scale all weights down proportionally.
   Short weights are negative. Any unused capital stays in cash and earns nothing.
7. Hold until the next month-end, then recompute.

Implementation notes
* "252 sessions of history" is read as 252 daily returns, i.e. 253 valid closes
  at the end of the window; ETFs with fewer are skipped.
* Volatility is the sample standard deviation (ddof=1) of simple daily returns;
  it is not annualised, since only ratios and ranks are used.
* If fewer than 6 ETFs qualify (the two legs would overlap) or a volatility is
  not positive, the portfolio holds cash (from the extraction notes).
* Ties in volatility are broken by ticker name so the ranking is deterministic.
* Short gross 0.5 plus long gross at most 1.5 never exceeds 2, so the rule-6
  scaling is kept only as a safeguard.
* The engine's forced initial decision (not a month-end) uses the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 252
N_LEG = 3
SHORT_GROSS = 0.5
MAX_LONG_GROSS = 1.5
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SHY", "IEF", "TLT", "TIP", "AGG", "MBB", "VCSH", "LQD", "HYG", "EMB"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(VOL_WINDOW + 1):]
        vols: dict[str, float] = {}
        for t in self.universe:
            if t not in window.columns:
                continue
            px = window[t]
            if len(px) < VOL_WINDOW + 1 or px.isna().any() or (px <= 0).any():
                continue
            vol = float(px.pct_change().iloc[1:].std())
            if math.isfinite(vol) and vol > 0.0:
                vols[t] = vol

        if len(vols) < 2 * N_LEG:
            return {}

        ranked = sorted(vols, key=lambda t: (vols[t], t))
        longs = ranked[:N_LEG]
        shorts = ranked[-N_LEG:]

        def leg(tickers: list[str]) -> dict[str, float]:
            inv = {t: 1.0 / vols[t] for t in tickers}
            total = sum(inv.values())
            return {t: v / total for t, v in inv.items()}

        mean_long = sum(vols[t] for t in longs) / N_LEG
        mean_short = sum(vols[t] for t in shorts) / N_LEG
        long_gross = min(SHORT_GROSS * mean_short / mean_long, MAX_LONG_GROSS)

        out: dict[str, float] = {}
        for t, w in leg(longs).items():
            out[t] = long_gross * w
        for t, w in leg(shorts).items():
            out[t] = -SHORT_GROSS * w

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: w * scale for t, w in out.items()}
        return {t: float(w) for t, w in out.items()}
