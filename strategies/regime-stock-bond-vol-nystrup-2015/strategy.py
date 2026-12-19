"""Regime-based stock/bond allocation (volatility-regime proxy).

Paper: Nystrup, P., Hansen, B. W., Madsen, H. and Lindstrom, E. (2015),
"Regime-Based Versus Static Asset Allocation: Letting the Data Speak",
The Journal of Portfolio Management 42(1), 103-109. doi:10.3905/jpm.2015.42.1.103

Rules (meta.json "rules"):
1. Each week-end, compute ACWI daily simple returns over the available history
   (up to about 700 sessions).
2. Compute an EWMA volatility series with lambda 0.94 (variance recursion,
   initialised with the variance of the first 20 returns).
3. Compute the benchmark volatility as the median of the EWMA volatility over
   the last 500 sessions.
4. Run a two-state regime filter over the history. The state starts as calm. It
   switches to stress when EWMA vol exceeds 1.25 times the benchmark, and back
   to calm when it falls below 1.0 times the benchmark. Between the two
   thresholds the state does not change. The current state is the final value
   after the loop.
5. Calm state: weight ACWI 0.8 and IEF 0.2. Stress state: weight ACWI 0.2 and
   IEF 0.8. Weights sum to 1 and there is no leverage or shorting.
6. Expect the stress state roughly 20-30% of the time.

Implementation notes
* Only ACWI returns drive the regime signal.
* With fewer than 520 priced ACWI sessions in the window, hold 50/50 (extraction
  note). lookback = 700 sessions, so this only matters if data were short.
* EWMA: the initial variance is the population variance (ddof=0) of the first 20
  returns and is the first value of the series (assigned to the 20th return);
  each later return updates v = 0.94 * v + 0.06 * r^2. Volatility = sqrt(v).
  Annualisation is irrelevant because only ratios to the benchmark are used.
* The hysteresis loop starts at the first point of the EWMA series where a
  500-value median can be computed (the 500th EWMA value) and runs to the end,
  comparing every value with the single final benchmark (median of the last 500
  EWMA values), as the extraction notes specify.
* Rule 6 is an expectation, not a rule; it is not enforced.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "ACWI"
BOND = "IEF"
LAMBDA = 0.94
INIT_RETURNS = 20
BENCH_WINDOW = 500
MIN_SESSIONS = 520
ENTER_STRESS = 1.25
EXIT_STRESS = 1.0
CALM_WEIGHTS = {"ACWI": 0.8, "IEF": 0.2}
STRESS_WEIGHTS = {"ACWI": 0.2, "IEF": 0.8}
NEUTRAL_WEIGHTS = {"ACWI": 0.5, "IEF": 0.5}


class Strategy(BaseStrategy):
    universe = ["ACWI", "IEF"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[SIGNAL].dropna()
        if len(close) < MIN_SESSIONS:
            return dict(NEUTRAL_WEIGHTS)

        rets = close.pct_change().dropna().to_numpy(dtype=float)
        if len(rets) < INIT_RETURNS:
            return dict(NEUTRAL_WEIGHTS)

        # EWMA variance recursion, initialised with the first 20 returns' variance.
        var = float(np.var(rets[:INIT_RETURNS]))
        variances = [var]
        for r in rets[INIT_RETURNS:]:
            var = LAMBDA * var + (1.0 - LAMBDA) * r * r
            variances.append(var)
        vol = np.sqrt(np.asarray(variances, dtype=float))

        if len(vol) < BENCH_WINDOW:
            return dict(NEUTRAL_WEIGHTS)
        bench = float(np.median(vol[-BENCH_WINDOW:]))
        if not np.isfinite(bench) or bench <= 0.0:
            return dict(NEUTRAL_WEIGHTS)

        # Two-state hysteresis filter, starting calm.
        stress = False
        for v in vol[BENCH_WINDOW - 1:]:
            if not stress and v > ENTER_STRESS * bench:
                stress = True
            elif stress and v < EXIT_STRESS * bench:
                stress = False

        chosen = STRESS_WEIGHTS if stress else CALM_WEIGHTS
        return {t: float(w) for t, w in chosen.items()}
