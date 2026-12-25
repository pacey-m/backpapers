"""Weekly sentiment (VIX regime) timing of long Treasuries.

Paper: Pérez de Juan, A., Gómez Martínez, R., Medrano-García, M. L. and
Cachón Rodríguez, G. (2026), "Sentiment-Based Machine Learning Forecasting of
U.S. 30-Year Treasury Bond Returns", Revista de Métodos Cuantitativos para la
Economía y la Empresa. doi:10.46661/revmetodoscuanteconempresa.733

Rules (meta.json "rules"):
1. Decision once a week on the last session of each week, using closing values.
2. Compute the 26-week sentiment baseline as the mean of ^VIX daily closes over
   the last 130 sessions, including the decision day.
3. Compute the current sentiment level as the mean of ^VIX closes over the last
   5 sessions.
4. If the 5-session mean exceeds the 130-session mean (elevated fear), set the
   TLT weight to +1.0.
5. Otherwise (calm sentiment), set the TLT weight to -0.5, a short position.
6. The ^VIX weight is always 0. No other positions, and the rest of the capital
   stays in uninvested cash.
7. Expected to be long about half the time and short the other half; there is
   no flat state. Trades execute at the next session's close.

Implementation notes
* ^VIX is a signal only; its weight is always 0.0.
* The 5-session mean is compared with the 130-session mean (both include the
  decision day). A tie counts as "otherwise" (short).
* Each weekly decision sets the TLT weight back to its target (+1.0 or -0.5),
  so drift since the last decision is rebalanced away.
* If fewer than 130 valid ^VIX closes are available (should not happen given
  the lookback and the engine's late-start rule), hold no position.
* The engine's forced first decision may not fall on a week-end; the rule is
  applied there on the latest closes all the same.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

BASELINE_WINDOW = 130
CURRENT_WINDOW = 5
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["TLT", "^VIX"]
    rebalance = "W"
    lookback = 140

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        vix = prices["^VIX"].iloc[-BASELINE_WINDOW:]
        if len(vix) < BASELINE_WINDOW or vix.isna().any():
            return {"TLT": 0.0, "^VIX": 0.0}
        baseline = float(vix.mean())
        current = float(vix.iloc[-CURRENT_WINDOW:].mean())
        tlt = LONG_WEIGHT if current > baseline else SHORT_WEIGHT
        return {"TLT": float(tlt), "^VIX": 0.0}
