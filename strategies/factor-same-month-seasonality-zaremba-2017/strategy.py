"""Same-month seasonality in factor premia (US factor ETFs).

Paper: Zaremba, A. (2017), "Seasonality in the cross section of factor premia",
Investment Analysts Journal. doi:10.1080/10293523.2017.1326219

Rules (meta.json "rules"):
1. Define six monthly factor returns from month-end adjusted closes: MKT = SPY
   return; SMB = IWM return minus SPY return; HML = IVE return minus IVW return;
   MOM = MTUM return minus SPY return; QUAL = QUAL return minus SPY return;
   LOWRISK = USMV return minus SPY return.
2. At each month-end, identify the upcoming calendar month (for example July
   when deciding at the end of June).
3. For each factor, take the factor's returns in that same calendar month one
   year ago and two years ago (month-end to month-end), and average the two.
   If only one of the two is available, use that one. Skip a factor if neither
   is available.
4. Rank the factors by this average. Go long the top 2 and short the bottom 2.
5. Each selected factor gets a weight of 0.20 of NAV. A long factor holds +0.20
   in its long ETF and -0.20 in its benchmark leg (SPY for SMB, MOM, QUAL and
   LOWRISK; IVW for HML). A short factor reverses the signs. MKT is just +0.20
   or -0.20 in SPY. Add up weights per ticker.
6. Hold until the next month-end, then recompute. Gross exposure is at most
   1.6. Remaining capital stays in cash. No position is taken until at least
   one past same-month observation exists for 4 or more factors.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. A
  month's return is close(end of month) / close(end of previous month) - 1; a
  factor return is the difference of its legs' returns.
* The upcoming month is the calendar month after the decision date's month.
  On the engine's one forced initial decision (late December, not a month-end)
  this gives January, the month the portfolio is first held in.
* lookback = 700 sessions (about 33 months) covers the month-end before the
  target month two years ago, so both lags are normally available; the
  one-lag fallback and the 4-factor minimum are implemented anyway.
* Ties in the ranking are broken by the fixed factor order below.
* If fewer than 4 factors are rankable, the portfolio is all cash.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# factor: (long leg, benchmark leg or None)
FACTORS: list[tuple[str, str, str | None]] = [
    ("MKT", "SPY", None),
    ("SMB", "IWM", "SPY"),
    ("HML", "IVE", "IVW"),
    ("MOM", "MTUM", "SPY"),
    ("QUAL", "QUAL", "SPY"),
    ("LOWRISK", "USMV", "SPY"),
]
LAGS_MONTHS = (12, 24)
N_SIDE = 2
FACTOR_WEIGHT = 0.20
MIN_FACTORS = 4


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IVE", "IVW", "MTUM", "QUAL", "USMV"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        full_range = pd.period_range(month_end.index[0], month_end.index[-1], freq="M")
        month_end = month_end.reindex(full_range)
        leg_ret = month_end / month_end.shift(1) - 1.0

        target = pd.Period(ctx.date, freq="M") + 1
        scores: list[tuple[float, int, str, str, str | None]] = []
        for order, (name, long_leg, bench) in enumerate(FACTORS):
            obs: list[float] = []
            for lag in LAGS_MONTHS:
                p = target - lag
                if p not in leg_ret.index:
                    continue
                r = float(leg_ret.loc[p, long_leg])
                if bench is not None:
                    r -= float(leg_ret.loc[p, bench])
                if math.isfinite(r):
                    obs.append(r)
            if obs:
                scores.append((sum(obs) / len(obs), order, name, long_leg, bench))

        out = {t: 0.0 for t in self.universe}
        if len(scores) < MIN_FACTORS:
            return out

        ranked = sorted(scores, key=lambda s: (-s[0], s[1]))
        picks = [(s, 1.0) for s in ranked[:N_SIDE]] + [(s, -1.0) for s in ranked[-N_SIDE:]]
        for (_, _, _, long_leg, bench), sign in picks:
            out[long_leg] += sign * FACTOR_WEIGHT
            if bench is not None:
                out[bench] -= sign * FACTOR_WEIGHT
        return {t: float(w) for t, w in out.items()}
