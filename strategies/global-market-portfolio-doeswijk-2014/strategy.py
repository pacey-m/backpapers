"""Global multi-asset market portfolio (fixed weights).

Paper: Doeswijk, R. Q., Lam, T. and Swinkels, L. A. P. (2014), "The Global
Multi-Asset Market Portfolio, 1959-2012", Financial Analysts Journal 70(2).
doi:10.2469/faj.v70.n2.1

Rules (meta.json "rules"):
1. On the last session of each month, set the portfolio to the fixed target
   weights below. There is no signal, and the portfolio is always fully
   invested, long only, without leverage.
2. Equities: VT 36%.
3. Private equity: PSP 4%.
4. Real estate: VNQ 2.5% and VNQI 2.5%.
5. High-yield bonds: HYG 2%.
6. Emerging-market debt: EMB 3%.
7. Investment-grade credit: LQD 19%.
8. Government bonds: IEF 14% and BWX 14%.
9. Inflation-linked bonds: TIP 3%.
10. The weights sum to 100%. They stay the same at every rebalance and are not
    updated for later changes in market values.

Implementation notes
* The weights use neither prices nor the context, so lookback is a single row.
* The engine's one forced initial decision, which is not a month-end, gets the
  same target weights, so the portfolio is invested when reporting starts.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEIGHTS = {
    "VT": 0.36,
    "PSP": 0.04,
    "VNQ": 0.025,
    "VNQI": 0.025,
    "HYG": 0.02,
    "EMB": 0.03,
    "LQD": 0.19,
    "IEF": 0.14,
    "BWX": 0.14,
    "TIP": 0.03,
}


class Strategy(BaseStrategy):
    universe = ["VT", "PSP", "VNQ", "VNQI", "HYG", "EMB", "LQD", "IEF", "BWX", "TIP"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {ticker: TARGET_WEIGHTS[ticker] for ticker in self.universe}
